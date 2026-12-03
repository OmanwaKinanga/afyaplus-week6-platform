# AfyaPlus Platform (Capstone 6)

Enterprise wrapper around the Week 2 RAG agent: FastAPI + JWT + Docker +
MCP server + LangChain agent.

## Layout
- `api/main.py` - FastAPI app (JWT auth, /token, /health, /triage)
- `api/requirements.txt`
- `agent/triage_agent.py` - LangChain triage agent
- `mcp_server/server.py` - MCP server (2 tools + 1 resource)
- `clinics.json` - clinic directory data
- `Dockerfile`, `.dockerignore`
- `CONTRIBUTING.md`
- `memo.md`

## Quick start
```bash
cd api && pip install -r requirements.txt && uvicorn main:app --reload
# in another shell, from repo root:
python mcp_server/server.py   # MCP stdio server
```

## Docker
```bash
docker build -t afyaplus-platform .
docker run -p 8000:8000 afyaplus-platform
```

## API usage
```bash
TOKEN=$(curl -s -X POST localhost:8000/token -H 'Content-Type: application/json' \
  -d '{"username":"nurse","password":"afya2024"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')
curl -X POST localhost:8000/triage -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"message":"My baby has a high fever and is vomiting","session_id":"test1"}'
```
