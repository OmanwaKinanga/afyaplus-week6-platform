"""Runs the clinic agent on a few questions and saves what happened to docs/evidence/agent_transcripts.md.

Needs OPENAI_API_KEY in .env for the real gpt-4o-mini run (otherwise the stub is used).
Run from the repo root: python scripts/agent_transcripts.py
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agent.clinic_agent import ask_agent  # noqa: E402

QUESTIONS = [
    ("success", "Which clinic in Nairobi offers dental care and does it accept SHA?"),
    ("success", "I need maternity services near Thika. What is the phone number and opening hours?"),
    ("success", "Is there a clinic in Mombasa that does x-rays?"),
    ("data cannot answer", "How much does a dental filling cost at AfyaPlus Karen?"),
    ("data cannot answer", "Which doctor is on duty at Westlands today and how long is the waiting time?"),
]

lines = ["# Week 6 agent transcripts", "",
         "The agent only answers from the MCP tools (find_clinics, get_clinic). "
         "Questions the clinic data cannot answer should get \"The clinic data cannot answer this.\"", ""]
for i, (kind, q) in enumerate(QUESTIONS, 1):
    rid = f"transcript-{i:02d}"
    start = time.time()
    out = ask_agent(q, request_id=rid)
    secs = round(time.time() - start, 1)
    print(f"[{kind}] {q}\n -> {out['answer']}\n")
    lines += [f"## {i}. Expected: {kind}", "", f"**Question:** {q}", "",
              f"**Answer ({out['model']}, {secs}s):** {out['answer']}", "",
              f"**Tools called:** {', '.join(out['tools_used']) or 'none'}  ",
              f"**request_id:** `{rid}` (same id appears in logs/mcp.log for each tool call)", ""]
Path("docs/evidence").mkdir(parents=True, exist_ok=True)
Path("docs/evidence/agent_transcripts.md").write_text("\n".join(lines))
print("saved docs/evidence/agent_transcripts.md")
