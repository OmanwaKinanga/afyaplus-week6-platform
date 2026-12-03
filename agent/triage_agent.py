"""LangChain triage agent used by the platform API.

Simple emergency/non-emergency classifier with memory. Swap the model for
gpt-4o-mini by setting ENGINE=cloud and OPENAI_API_KEY in .env.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

_sessions = {}

SYSTEM_PROMPT = """You are the AfyaPlus Health triage assistant.
Classify the patient message as EMERGENCY, URGENT or ROUTINE.
Reply with ONE JSON object only:
{"priority": "EMERGENCY|URGENT|ROUTINE", "reason": "one line", "action": "what to do next"}
Never give medical advice. If unsure, choose URGENT."""


def get_llm():
    if os.getenv("ENGINE", "local") == "cloud":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=os.getenv("CLOUD_MODEL", "gpt-4o-mini"), temperature=0)
    from langchain_ollama import ChatOllama
    return ChatOllama(model=os.getenv("OLLAMA_MODEL", "qwen3.5:latest"), temperature=0)


def run_triage(message: str, session_id: str) -> dict:
    from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

    if session_id not in _sessions:
        _sessions[session_id] = []

    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=SYSTEM_PROMPT),
        MessagesPlaceholder("history"),
        HumanMessage(content="{message}"),
    ])
    chain = prompt | llm
    history = _sessions[session_id]
    out = chain.invoke({"history": history, "message": message})
    history.append(HumanMessage(content=message))
    history.append(AIMessage(content=out.content))
    return {"reply": out.content, "session_turns": len(history) // 2}
