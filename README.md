# Multi-Agent Harness

A local-first learning project for building a reliable assistant one layer at a time. It includes a Streamlit chat UI, SQLite persistence, a small supervisor that routes work to specialist agents, safe tools, explicit approval for email actions, and an inspectable run trace.

This project is an independent implementation informed by the architecture and learning path in [mayank953/multi-agent-harness](https://github.com/mayank953/multi-agent-harness) (MIT). It does not copy that repository's source code.

## What it can do

- Answer from the included CreateHQ policy documents.
- Find demo colleagues, calculate arithmetic, and remember or forget user facts.
- Route requests to policy, people, and general assistant specialists.
- Draft email actions and pause for approval before recording them in the local outbox.
- Persist conversations, memories, and approved outbox entries in SQLite.
- Show the tool and routing steps for each conversation.
- Run offline by default. An OpenAI-compatible chat completion endpoint is optional.

## Project outline

1. **Chat foundation** — local UI, conversation history, configurable model adapter.
2. **Tools** — policy search, people directory, calculator, memory, email draft.
3. **Harness controls** — bounded tool loop, error handling, input checks, trace events.
4. **Persistence** — SQLite conversations, user memories, and outbox.
5. **Human approval** — review, edit, approve, or reject email drafts.
6. **Multi-agent routing** — supervisor selects a focused specialist for each request.
7. **Next steps** — add MCP adapters, richer guardrails, evaluation cases, tracing backend, API service, Postgres, and cloud deployment.

## Run locally

Requires Python 3.11 or newer.

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
streamlit run app.py
```

The default provider is `fake`, which requires no credentials. To use an OpenAI-compatible endpoint, copy `.env.example` to `.env` and set `MODEL_PROVIDER=openai`, `OPENAI_API_KEY`, and optionally `OPENAI_BASE_URL` and `OPENAI_MODEL`. The adapter uses the chat-completions API; tool execution remains controlled by the application.

## Project layout

```text
app.py                    Streamlit interface
src/harness/              routing, model adapter, tools, and SQLite store
data/docs/                sample company policies
.env.example              optional model settings
```

## Safety and scope

The sample email tool only writes to a local SQLite outbox after a user approves it. It does not send real email. The included directory and policies are fictional demo data. This is a learning MVP, not a production deployment; authentication, authorization, rate limiting, robust model evaluations, and production-grade isolation are future work.

## License

This implementation is licensed under the MIT License. See [LICENSE](LICENSE).
