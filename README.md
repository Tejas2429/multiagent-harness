# Multi-Agent Harness

A full local-first implementation of the learning path in [mayank953/multi-agent-harness](https://github.com/mayank953/multi-agent-harness), expanded through the reference's advanced service and AWS-ready design. The upstream project is MIT licensed; its copyright and license notice are retained. This repository is prepared for a no-cost local workflow. No cloud stack is deployed.

## Included capabilities

- Streamlit chat with streaming responses, multiple chats, demo identities, and model/provider selection.
- Swappable model layer: deterministic offline `fake` mode or a local Ollama model. Hosted model adapters remain optional and disabled by default.
- Agent loop with tools for company document retrieval, arithmetic, people lookup, time, web search, page fetch, memory, and email drafts.
- MCP adapters and local MCP servers; optional external MCP services fail independently so a missing server does not prevent the app from starting.
- Harness middleware for call limits, retries/fallback, tool errors, context management and summarization, PII redaction, URL safety, and tool policy checks.
- SQLite chat checkpoints and long-term user memories, with optional PostgreSQL persistence.
- Decision-model guardrails for input, output, and risky tool calls; explicit human approval for email actions.
- Supervisor with docs, web, and people specialists, isolated specialist context, a task list, and optional model routing.
- Local run tracing, optional Langfuse integration, and an evaluation runner with a golden set and pass-k scoring.
- FastAPI service with bearer-token auth, readiness and health endpoints, per-user rate limiting, request IDs, and structured logs.
- Docker and Docker Compose for a local API, Streamlit UI, and PostgreSQL stack.
- Optional AWS CDK reference implementation for S3, Bedrock, Aurora, ECS, secrets, and monitoring. It is not deployed and will incur charges if provisioned.

## Staged project outline

1. Chat and swappable providers
2. Agent loop and local tools
3. MCP connections
4. Middleware, limits, retries, safety hooks, and context management
5. Durable chat and long-term memory
6. Input/output guardrails and human approval
7. Supervisor and specialist agents
8. Tracing and offline evaluations
9. API service, authentication, rate limits, PostgreSQL, containers
10. Optional AWS adapters and infrastructure as code

## Free local setup

Requires Python 3.11+. Install [`uv`](https://docs.astral.sh/uv/) or use pip.

```powershell
uv sync
Copy-Item .env.example .env
uv run streamlit run app.py
```

`MODEL=fake` works offline with no key or account. For more natural local answers, install [Ollama](https://ollama.com/) and pull a model, then set `MODEL=ollama:<model>` (for example `ollama:qwen2.5:7b`) and install the optional integration with `uv sync --extra local-model`. The model runs on your own machine; response quality and speed depend on its hardware and model.

The free MCP setup uses the bundled directory server and local `uvx` servers for time and page fetch. For free web search, the project includes a local DuckDuckGo MCP adapter (subject to the public service's availability and usage limits). No Tavily key is needed. To keep all calls offline, set `MCP_SERVERS=directory`.

## Optional local services

```powershell
# API service
uv run uvicorn harness_demo.service.api:app --reload

# Run the golden-set evaluation using the configured model
uv run python -m harness_demo.evals

# Local production-like stack (Docker required)
docker compose up --build
```

The API exposes `/healthz` and `/readyz`; in development it supports demo tokens. Configure real tokens with `API_TOKENS=token:user_id`. For multi-process persistence use PostgreSQL with `uv sync --extra postgres` and `DATABASE_URL`; SQLite remains the zero-setup default. Redis is an optional shared rate-limit backend.

## Optional integrations that can cost money

The default workflow does not call paid APIs or cloud resources. Hosted OpenAI, Anthropic, OpenRouter, Langfuse cloud, AWS Bedrock/S3/Aurora/ECS, and hosted MCP services are optional integrations. Their SDKs are optional extras where possible; usage may incur charges. The `infra/` CDK template is a reference only. Review [docs/AWS.md](docs/AWS.md) and your provider's current pricing before deploying anything. No infrastructure has been deployed by this project.

## Documentation

- [Current implementation map and free-path limits](docs/CURRENT_IMPLEMENTATION.md)
- [System architecture](docs/ARCHITECTURE.md)
- [High-level design](docs/HLD.md)
- [Low-level design](docs/LLD.md)
- [Optional AWS design and cost-bearing resources](docs/AWS.md)
- [Step guides](docs/steps/)
- [Learning scripts](learn/)

## License and attribution

MIT. This repository extends the open-source learning design by Mayank Aggarwal; see [LICENSE](LICENSE) for the retained MIT notice.
