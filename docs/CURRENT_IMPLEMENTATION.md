# Current implementation map

This page describes the code in this repository. The detailed architecture pages were imported from the upstream branch 08 design and remain useful conceptually, but references there to branches 09/10 being planned, CI, and a 62-test suite do not describe this checkout. This checkout contains the advanced API and AWS adapters; it does not include or run the upstream automated test suite.

## Runtime map

| Capability | Implementation |
|---|---|
| Streamlit interface, chat selection, approval pause/resume, trace, memory panel | `app.py` |
| Supervisor graph, specialist agents, model routing, task planning | `src/harness_demo/agent.py`, `agents.py`, `prompts.py` |
| Provider adapter and offline fake model | `models.py`, `fake_model.py`; `MODEL=fake` is offline. Ollama is optional and local. |
| Company documents, calculator, approved local email outbox | `tools.py`, `docs_source.py`, `data/docs/` |
| MCP connections and local directory/web search servers | `mcp_tools.py`, `servers/`; DuckDuckGo search requires internet but no API key. |
| Middleware, safety, policy checks, retries, memory extraction | `middleware.py`, `guardrails.py`, `decisions.py`, `memory.py` |
| Durable state | SQLite by default in `persistence.py`; PostgreSQL is optional. |
| Run traces and golden-set evaluation | `observability.py`, `evals.py`; Langfuse is optional. |
| Service API, bearer auth, rate limits, request logs | `service/api.py`, `auth.py`, `ratelimit.py`, `logs.py` |
| Local containers | `Dockerfile`, `docker-compose.yml` |
| Optional cloud integration | `docs_source.py`, `models.py`, `config.py`, `infra/`; this code has not been deployed. |

## Free path and limits

- Use `MODEL=fake` for offline demos and deterministic tool flows.
- Use Ollama for natural model responses without a hosted model bill; model downloads and local compute use your own bandwidth and hardware.
- DuckDuckGo web search, time, and page fetch need network access. External search results and pages are untrusted inputs; the web specialist is isolated and private/local fetch targets are blocked.
- Email approval is fully demonstrated, but the approved action saves a draft in a user-scoped local outbox. No real email is sent.
- AWS infrastructure is included as an optional reference only. Provisioning it can incur charges.

## Verification performed for this expansion

The dependency environment was resolved with `uv sync`. Python syntax compilation and Ruff linting passed for the application, core package, MCP servers, and CDK source. No automated test suite was run or added in this expansion.
