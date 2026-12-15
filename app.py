"""Run with: streamlit run app.py"""

from __future__ import annotations

import uuid
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from harness.agents import run_turn
from harness.store import Store

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
st.set_page_config(page_title="CreateHQ Assistant", page_icon="💬", layout="wide")


@st.cache_resource
def get_store() -> Store:
    return Store()


store = get_store()
if "user_id" not in st.session_state:
    st.session_state.user_id = "demo-user"
if "thread_id" not in st.session_state:
    st.session_state.thread_id = uuid.uuid4().hex
if "pending_email" not in st.session_state:
    st.session_state.pending_email = None
if "trace" not in st.session_state:
    st.session_state.trace = []

with st.sidebar:
    st.title("CreateHQ Assistant")
    st.caption("Local multi-agent harness · demo user")
    if st.button("＋ New chat", use_container_width=True):
        st.session_state.thread_id = uuid.uuid4().hex
        st.session_state.pending_email = None
        st.session_state.trace = []
        st.rerun()
    threads = store.threads(st.session_state.user_id)
    if threads:
        options = {t["id"]: t["title"] for t in threads}
        selected = st.selectbox("Recent chats", list(options), format_func=lambda x: options[x])
        if selected != st.session_state.thread_id:
            st.session_state.thread_id = selected
            st.session_state.pending_email = None
            st.rerun()
    st.divider()
    st.caption("Model provider: " + __import__("os").getenv("MODEL_PROVIDER", "fake"))
    with st.expander(f"Memory · {len(store.memories(st.session_state.user_id))}"):
        for fact in store.memories(st.session_state.user_id):
            left, right = st.columns([5, 1])
            left.write(fact)
            if right.button("×", key="forget-" + fact):
                store.forget(st.session_state.user_id, fact)
                st.rerun()
    with st.expander(f"Local outbox · {len(store.outbox(st.session_state.user_id))}"):
        for item in store.outbox(st.session_state.user_id):
            st.write(f"**To:** {item['recipient']}  \n**Subject:** {item['subject']}")
    with st.expander("Run trace"):
        for item in st.session_state.trace:
            st.caption("• " + item)

st.title("💬 CreateHQ Assistant")
st.caption("Ask about company policies, find a colleague, calculate, or save a memory.")
for message in store.messages(st.session_state.user_id, st.session_state.thread_id):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

pending = st.session_state.pending_email
if pending:
    st.subheader("Review email draft")
    recipient = st.text_input("Recipient", value=pending["recipient"])
    subject = st.text_input("Subject", value=pending["subject"])
    body = st.text_area("Body", value=pending["body"], height=150)
    approve, reject = st.columns(2)
    if approve.button("Approve to local outbox", type="primary"):
        store.approve_email(st.session_state.user_id, recipient, subject, body)
        st.session_state.pending_email = None
        st.session_state.trace.append("User approved email draft; saved to local outbox.")
        st.success("Approved and saved to the local outbox. No email was sent.")
        st.rerun()
    if reject.button("Reject draft"):
        st.session_state.pending_email = None
        st.session_state.trace.append("User rejected email draft.")
        st.info("Draft rejected.")
        st.rerun()

if prompt := st.chat_input("Message the assistant…", disabled=bool(st.session_state.pending_email)):
    history = store.messages(st.session_state.user_id, st.session_state.thread_id)
    store.add_message(st.session_state.user_id, st.session_state.thread_id, "user", prompt)
    result = run_turn(st.session_state.user_id, prompt, history, store)
    store.add_message(st.session_state.user_id, st.session_state.thread_id, "assistant", result.answer)
    st.session_state.trace = result.trace
    st.session_state.pending_email = result.pending_email
    st.rerun()
