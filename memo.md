# Capstone 6 memo - AfyaPlus platform

## What was built
- FastAPI service with JWT auth (`/token`, `/health`, `/triage`)
- Pydantic request models
- Dockerfile for containerised deploy
- MCP server with 2 tools (find_clinic, get_clinic) + 1 resource (clinics://all)
- LangChain triage agent behind the authenticated `/triage` endpoint
- CONTRIBUTING.md with merge-conflict policy

## How the pieces connect
1. Client POSTs /token with username/password -> receives JWT.
2. Client calls POST /triage with `Authorization: Bearer <jwt>`.
3. API verifies JWT, runs the LangChain agent, returns triage JSON.
4. MCP server can be plugged into Claude Desktop or any MCP client to
   query the clinic directory (clinics.json).

## Risks
- Demo users in code - replace with a real user store before production.
- JWT secret in .env - never commit it.
- Ollama model must be running locally for the agent to work offline.
