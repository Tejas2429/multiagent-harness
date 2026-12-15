"""Supervisor, specialist routing, and guarded tool execution."""

from __future__ import annotations

import ast
import operator
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from .model import answer_with_model
from .store import Store

PEOPLE = [
    {"name": "Maya Chen", "team": "People Operations", "email": "maya.chen@createhq.example"},
    {"name": "Arjun Rao", "team": "Engineering", "email": "arjun.rao@createhq.example"},
    {"name": "Leah Kim", "team": "IT Support", "email": "leah.kim@createhq.example"},
]


@dataclass
class RunResult:
    answer: str
    specialist: str
    trace: list[str] = field(default_factory=list)
    pending_email: dict[str, str] | None = None


def safe_calculate(expression: str) -> str:
    """Evaluate arithmetic syntax only; never evaluate arbitrary Python."""
    tree = ast.parse(expression, mode="eval")
    ops: dict[type[ast.operator], Callable[[float, float], float]] = {
        ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
    }
    unary = {ast.UAdd: operator.pos, ast.USub: operator.neg}

    def visit(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Exponent is too large")
            return ops[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in unary:
            return unary[type(node.op)](visit(node.operand))
        raise ValueError("Only basic arithmetic is supported")

    return f"{visit(tree):g}"


def _search_docs(query: str) -> str:
    docs_dir = Path(__file__).resolve().parents[2] / "data" / "docs"
    terms = {t.lower() for t in re.findall(r"[a-zA-Z]{3,}", query)}
    hits = []
    for path in docs_dir.glob("*.md"):
        text = path.read_text(encoding="utf-8")
        score = sum(text.lower().count(term) for term in terms)
        if score:
            hits.append((score, path.stem.replace("-", " "), text))
    hits.sort(reverse=True)
    return "\n\n".join(f"{name}:\n{body}" for _, name, body in hits[:2]) or \
        "No matching company policy document was found."


def run_turn(user_id: str, prompt: str, history: list[dict[str, str]], store: Store) -> RunResult:
    cleaned = prompt.strip()
    trace = ["Input accepted and length checked."]
    if not cleaned or len(cleaned) > 4000:
        return RunResult("Please enter a message under 4,000 characters.", "guardrail", trace)

    lower = cleaned.lower()
    if any(x in lower for x in ("policy", "leave", "vacation", "remote work", "work from home")):
        specialist = "Policy specialist"
        trace.append("Supervisor routed request to Policy specialist.")
        evidence = _search_docs(cleaned)
        trace.append("Searched local policy documents.")
        answer = answer_with_model(cleaned, history, evidence=evidence,
                                   memories=store.memories(user_id), specialist=specialist)
    elif any(x in lower for x in ("who is", "find", "colleague", "contact", "directory")):
        specialist = "People specialist"
        trace.append("Supervisor routed request to People specialist.")
        found = [p for p in PEOPLE if any(part.lower() in lower for part in p["name"].split())
                 or any(part in lower for part in p["team"].lower().split())]
        evidence = "\n".join(f"{p['name']} — {p['team']} — {p['email']}" for p in found)
        if not evidence:
            evidence = "Demo directory: " + "; ".join(
                f"{p['name']} ({p['team']}, {p['email']})" for p in PEOPLE)
        trace.append("Looked up the fictional employee directory.")
        answer = answer_with_model(cleaned, history, evidence=evidence,
                                   memories=store.memories(user_id), specialist=specialist)
    elif re.search(r"\d\s*[+*/%^-]\s*\d", cleaned):
        specialist = "Calculator"
        trace.append("Supervisor routed arithmetic to the calculator tool.")
        expression = re.sub(r"[^\d.()+\-*/%\s]", "", cleaned)
        try:
            answer = f"The result is {safe_calculate(expression)}."
        except (ValueError, SyntaxError, ZeroDivisionError) as exc:
            answer = f"I could not calculate that safely: {exc}."
    elif lower.startswith("remember that "):
        specialist = "Memory tool"
        fact = cleaned[len("remember that "):].strip()
        store.remember(user_id, fact)
        trace.append("Saved a user memory to SQLite.")
        answer = f"I’ll remember that: {fact}"
    elif lower in {"what do you remember?", "show my memories", "what do you know about me?"}:
        specialist = "Memory tool"
        memories = store.memories(user_id)
        trace.append("Read user memories from SQLite.")
        answer = "Here’s what I remember:\n" + "\n".join(f"- {m}" for m in memories) if memories else "I don’t have any saved memories yet."
    elif lower.startswith("forget that "):
        specialist = "Memory tool"
        fact = cleaned[len("forget that "):].strip()
        store.forget(user_id, fact)
        trace.append("Removed the requested memory from SQLite.")
        answer = "I removed that memory if it was saved."
    elif lower.startswith("draft an email to ") or lower.startswith("email "):
        specialist = "Email draft"
        match = re.search(r"(?:draft an email to|email)\s+([^,]+)(?:,\s*(.*))?", cleaned, re.I)
        recipient_text = match.group(1).strip() if match else ""
        recipient = next((p["email"] for p in PEOPLE if p["name"].lower() in recipient_text.lower()), recipient_text)
        body = (match.group(2).strip() if match and match.group(2) else "").strip()
        if not body:
            body = cleaned
        pending = {"recipient": recipient, "subject": "Message from CreateHQ Assistant", "body": body}
        trace.append("Email action paused for user approval; no message sent.")
        answer = "I drafted this email. Review it below and approve it to add it to your local outbox."
        return RunResult(answer, specialist, trace, pending)
    else:
        specialist = "General assistant"
        trace.append("Supervisor routed request to General assistant.")
        answer = answer_with_model(cleaned, history, evidence="", memories=store.memories(user_id), specialist=specialist)
    trace.append("Run completed.")
    return RunResult(answer, specialist, trace)
