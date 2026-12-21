# AfyaPlus Week 6 - Platform (FastAPI + JWT + Docker + MCP + LangChain agent)

Week 6 capstone. Turns the AfyaPlus triage idea into a small service other apps can call safely.

```
client --JWT--> FastAPI (api/)  --/triage--> gpt-4o-mini (stub without key)
                    |
                    +--/agent--> LangChain agent (agent/) --stdio--> MCP server (mcp_server/) --> clinics.json
logs/api.log and logs/mcp.log share the same request_id, so one request can be traced end to end
```

## Routes
| Method | Path | Who can call it | What it does |
|---|---|---|---|
| GET | `/health` | anyone | service name, version, status |
| POST | `/token` | anyone | log in, get a JWT (60 min) |
| POST | `/triage` | nurse, doctor, admin | EMERGENCY / URGENT / ROUTINE + next step + disclaimer |
| POST | `/agent` | any logged-in staff | clinic questions answered only from MCP tools |
| GET | `/admin/stats` | admin | call counters |

Errors: 401 no/invalid token or wrong password, 403 wrong role, 422 bad input (Pydantic).

Demo users (password from `DEMO_PASSWORD` in `.env`, default `afya-demo-2024`):
`nurse.wanjiru` (nurse), `dr.otieno` (doctor), `reception.amina` (receptionist), `admin.kamau` (admin).

## MCP server
`mcp_server/server.py` (FastMCP) has 2 tools and 1 resource over `clinics.json`:
- `find_clinics(service, area)` - clinics offering a service, optional area/county
- `get_clinic(clinic_id)` - phone, hours, SHA cover, wheelchair access
- resource `clinics://directory` - the whole directory

Bad input comes back as `{"error": ..., "hint": ...}` instead of crashing, so the agent can retry.
Try it with the inspector: `npx @modelcontextprotocol/inspector python -m mcp_server.server`

## Setup (Fedora)
```bash
uv venv --python 3.11 venv
source venv/bin/activate
uv pip install -r requirements-dev.txt
cp .env.example .env     # set OPENAI_API_KEY and a long JWT_SECRET
pytest -q                # 16 tests, uses the stub so no key needed
uvicorn api.main:app --reload
```

## Docker
```bash
docker build -t afyaplus-platform:1.0.0 .
docker run --rm -p 8000:8000 --env-file .env afyaplus-platform:1.0.0
bash scripts/curl_evidence.sh            # in another terminal
```
Image is `python:3.11-slim`, runs as a non-root user, has a HEALTHCHECK, and secrets are passed
with `--env-file` at run time (nothing secret is baked into the image). Size: about 391 MB.

## Evidence (docs/evidence/)
- `curl_evidence.md` - every route with 200 / 401 / 403 / 422 cases
- `agent_transcripts.md` - real gpt-4o-mini agent runs, including questions the data cannot answer
- `trace_logs.jsonl` - one request followed from api.log into mcp.log by `request_id`
- `merge_conflict.md` - a merge conflict I made on purpose and how I resolved it

See `memo.md` for design choices and risks, and `CONTRIBUTING.md` for the team workflow.
Release: tag `v1.0.0`.
