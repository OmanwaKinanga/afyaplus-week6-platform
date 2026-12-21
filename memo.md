# Week 6 memo - AfyaPlus platform

## What I built
- **FastAPI service** with 5 routes, Pydantic models for every request and response, and one JSON log line per request with a `request_id` (also returned in the `X-Request-ID` header).
- **JWT auth with roles.** `/token` gives a 60 minute token. `require_roles()` is one reusable dependency, so `/triage` (nurse, doctor, admin) and `/admin/stats` (admin) are protected the same way. A receptionist gets 403 on triage because she should not be making clinical calls.
- **Triage** uses gpt-4o-mini in JSON mode with a prompt that forbids diagnosis and medicine advice. Every answer carries a disclaimer. If the model returns an unknown priority it is bumped to URGENT (safer side).
- **MCP server** (FastMCP) with `find_clinics`, `get_clinic` and the `clinics://directory` resource. Tools check their input and return `error` + `hint` instead of raising.
- **LangChain agent** (`create_agent` + langchain-mcp-adapters) that starts the MCP server over stdio and may only answer from tool results. If the data does not have the answer (prices, doctor names, waiting times) it says "The clinic data cannot answer this."
- **Docker** image on python:3.11-slim, non-root user, healthcheck, dependency layer cached, about 391 MB.
- **Tracing**: the API passes its `request_id` to the MCP server as `TRACE_ID`, so the same id shows up in `logs/api.log` and `logs/mcp.log` (see `docs/evidence/trace_logs.jsonl`).

## Why these choices
- FastAPI + Pydantic gives 422 validation and OpenAPI docs (`/docs`) for free.
- JWT is stateless, so it works the same inside Docker or behind a load balancer.
- MCP keeps the clinic data behind a small, tested tool interface. The same server can be used by other MCP clients, not only my agent.
- A stub model (`USE_STUB=1` or no key) keeps tests free and lets the API run offline.

## Evidence
- 16 pytest tests pass (API status codes + MCP tool edge cases).
- `docs/evidence/curl_evidence.md`: 200, 401, 403 and 422 shown against the running container.
- `docs/evidence/agent_transcripts.md`: real gpt-4o-mini runs, 3 answerable and 2 "data cannot answer" questions.

## Risks and what I would do next
| Risk | Why it matters | Next step |
|---|---|---|
| Demo users and one shared password are in code | Anyone with the password can log in as admin | Real user table with hashed passwords, per-user passwords |
| JWT secret in `.env` | If leaked, anyone can make tokens | Use a secrets manager, rotate the secret, shorter token life + refresh tokens |
| Triage model can still be wrong | Under-triage of an emergency is the worst case | Keep the keyword emergency check before the model, human review, log and audit every EMERGENCY/URGENT |
| Agent cost and latency (~3-6 s, starts the MCP server per request) | Slow under load | Keep one MCP session open, cache directory, rate limit per user |
| No rate limiting or HTTPS in the container | Brute force on /token, tokens over plain HTTP | Put it behind a reverse proxy with TLS and rate limits |
| Patient messages are sent to OpenAI | Kenya Data Protection Act | Remove names/phone numbers before sending, data processing agreement, or self-hosted model |

## Decision
Good enough for an internal pilot with clinic staff (not patients), behind the clinic VPN, with the risks above tracked.
