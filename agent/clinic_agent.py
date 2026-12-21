"""LangChain agent that answers clinic questions using the MCP server's tools.

With OPENAI_API_KEY set it uses gpt-4o-mini. Without a key (or USE_STUB=1) it uses a
simple rule-based stub that still calls the real MCP tools, so the endpoint keeps working.
"""
import asyncio
import json
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")

CANNOT_ANSWER = "The clinic data cannot answer this."

SYSTEM_PROMPT = f"""You are the AfyaPlus clinic information assistant.
Answer ONLY from what the tools return. Use find_clinics to find clinics, then get_clinic for details
such as phone, opening hours, SHA cover or wheelchair access.
If the tools do not contain the answer (for example prices, doctor names, waiting times or medical advice),
reply exactly: "{CANNOT_ANSWER}" and say what information is missing.
Never give medical advice. Keep answers short."""

SERVICE_WORDS = {
    "dental": "dental", "dentist": "dental", "teeth": "dental", "maternity": "maternity", "antenatal": "maternity",
    "lab": "lab", "laboratory": "lab", "test": "lab", "pharmacy": "pharmacy", "medicine": "pharmacy",
    "child": "pediatrics", "children": "pediatrics", "pediatric": "pediatrics", "vaccin": "immunisation",
    "immunis": "immunisation", "x-ray": "xray", "xray": "xray", "physio": "physiotherapy", "general": "general",
}
UNANSWERABLE_WORDS = ["price", "cost", "how much", "doctor name", "waiting time", "wait time", "dose", "diagnos"]


def mcp_client(request_id: str) -> MultiServerMCPClient:
    env = dict(os.environ, TRACE_ID=request_id, PYTHONPATH=str(BASE))
    return MultiServerMCPClient({
        "clinics": {"command": sys.executable, "args": ["-m", "mcp_server.server"],
                    "transport": "stdio", "env": env, "cwd": str(BASE)},
    })


def tool_text(result) -> dict:
    if isinstance(result, list):
        result = "".join(part.get("text", "") if isinstance(part, dict) else str(part) for part in result)
    if isinstance(result, str):
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return {"text": result}
    return result


async def stub_agent(question: str, tools: dict) -> dict:
    q = question.lower()
    if any(w in q for w in UNANSWERABLE_WORDS):
        return {"answer": f"{CANNOT_ANSWER} The directory has locations, services, phone numbers and hours only.",
                "tools_used": []}
    service = next((s for w, s in SERVICE_WORDS.items() if w in q), "general")
    clinics = json.loads((BASE / "clinics.json").read_text())
    places = {c["area"].lower() for c in clinics} | {c["county"].lower() for c in clinics}
    area = next((p for p in places if p in q), "")
    found = tool_text(await tools["find_clinics"].ainvoke({"service": service, "area": area}))
    used = ["find_clinics"]
    if not found.get("clinics"):
        return {"answer": f"{CANNOT_ANSWER} {found.get('note') or found.get('error')}", "tools_used": used}
    first = found["clinics"][0]
    detail = tool_text(await tools["get_clinic"].ainvoke({"clinic_id": first["id"]}))["clinic"]
    used.append("get_clinic")
    sha = "accepts SHA" if detail["accepts_sha"] else "does not accept SHA"
    return {"answer": f"{detail['name']} offers {service}. Phone {detail['phone']}, open {detail['open_hours']}, "
                      f"and it {sha}.", "tools_used": used}


async def llm_agent(question: str, tool_list: list) -> dict:
    import httpx
    from langchain.agents import create_agent
    from langchain_openai import ChatOpenAI

    # langchain_openai shares one cached async httpx client across ChatOpenAI
    # instances. ask_agent() runs a fresh event loop per call, so the cached
    # client dies with the first loop ("Event loop is closed" on the 2nd call).
    # A per-call client keeps every asyncio.run self-contained.
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0,
                       http_async_client=httpx.AsyncClient())
    agent = create_agent(model, tool_list, system_prompt=SYSTEM_PROMPT)
    out = await agent.ainvoke({"messages": [{"role": "user", "content": question}]},
                              config={"recursion_limit": 8})
    used = [call["name"] for m in out["messages"] for call in (getattr(m, "tool_calls", None) or [])]
    return {"answer": out["messages"][-1].content, "tools_used": used}


async def _ask(question: str, request_id: str) -> dict:
    tool_list = await mcp_client(request_id).get_tools()
    tools = {t.name: t for t in tool_list}
    if os.getenv("USE_STUB", "0") == "1" or not os.getenv("OPENAI_API_KEY"):
        result = await stub_agent(question, tools)
        result["model"] = "stub-rules"
    else:
        result = await llm_agent(question, tool_list)
        result["model"] = "gpt-4o-mini"
    return result


def ask_agent(question: str, request_id: str = "cli") -> dict:
    return asyncio.run(_ask(question, request_id))


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "Which clinic in Nairobi offers dental care and does it accept SHA?"
    print(json.dumps(ask_agent(q), indent=2))
