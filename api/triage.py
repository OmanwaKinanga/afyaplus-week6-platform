"""The AI model call behind /triage.

Uses gpt-4o-mini when OPENAI_API_KEY is set. Without a key (or with USE_STUB=1)
it falls back to a simple keyword stub so the API contract still works.
"""
import json
import os

DISCLAIMER = ("AfyaPlus gives non-diagnostic guidance only; a qualified health provider makes all clinical decisions. "
         "AfyaPlus hutoa mwongozo tu; mtoa huduma wa afya aliye hitimishu ndiye hufanya maamuzi ya kliniki.")

SYSTEM_PROMPT = """You are the AfyaPlus triage assistant for clinics in Kenya.
Classify the caller's message as EMERGENCY, URGENT or ROUTINE.
Never diagnose and never suggest medicines or doses.
For EMERGENCY always tell them to call 999 or 112 or go to the nearest emergency department.
Reply with JSON only: {"priority": "...", "reason": "one short line", "next_step": "one short line"}"""

EMERGENCY_WORDS = ["chest pain", "not breathing", "can't breathe", "cannot breathe", "unconscious", "fainted",
                   "heavy bleeding", "seizure", "fits", "stroke", "suicide", "poison", "kifua", "kupumua", "damu nyingi"]
URGENT_WORDS = ["fever", "vomiting", "diarrhoea", "diarrhea", "pain", "pregnant", "rash", "homa", "kutapika", "maumivu"]


def use_stub() -> bool:
    return os.getenv("USE_STUB", "0") == "1" or not os.getenv("OPENAI_API_KEY")


def stub_triage(message: str) -> dict:
    text = message.lower()
    if any(w in text for w in EMERGENCY_WORDS):
        return {"priority": "EMERGENCY", "reason": "Message mentions a danger sign.",
                "next_step": "Call 999 or 112 now or go to the nearest emergency department."}
    if any(w in text for w in URGENT_WORDS):
        return {"priority": "URGENT", "reason": "Symptoms need a clinician today.",
                "next_step": "Book a same-day visit or call the clinic."}
    return {"priority": "ROUTINE", "reason": "No danger signs mentioned.",
            "next_step": "Book a normal appointment in the AfyaPlus app."}


def run_triage(message: str, patient_age=None, language="en") -> dict:
    if use_stub():
        result = stub_triage(message)
        model = "stub-keywords"
    else:
        from openai import OpenAI
        client = OpenAI()
        user_text = f"Language: {language}. Age: {patient_age}. Message: {message}"
        resp = client.chat.completions.create(
            model="gpt-4o-mini", temperature=0, max_tokens=150,
            response_format={"type": "json_object"},
            messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_text}],
        )
        result = json.loads(resp.choices[0].message.content)
        if result.get("priority") not in ("EMERGENCY", "URGENT", "ROUTINE"):
            result["priority"] = "URGENT"
        model = "gpt-4o-mini"
    result["disclaimer"] = DISCLAIMER
    result["model"] = model
    return result
