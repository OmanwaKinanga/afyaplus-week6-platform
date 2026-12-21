"""Plain Python functions behind the MCP tools, so they can be unit tested without an MCP client.

Every function checks its input and returns errors as data (a dict with "error" and "hint")
instead of raising, so the agent can read the problem and try again.
"""
import json
import logging
import os
import time
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CLINICS_FILE = BASE / "clinics.json"
LOG_DIR = Path(os.getenv("LOG_DIR", BASE / "logs"))
LOG_DIR.mkdir(parents=True, exist_ok=True)

KNOWN_SERVICES = ["general", "maternity", "dental", "lab", "pharmacy", "pediatrics",
                  "immunisation", "xray", "physiotherapy"]

_logger = logging.getLogger("afyaplus.mcp")
if not _logger.handlers:
    _logger.setLevel(logging.INFO)
    _logger.addHandler(logging.FileHandler(LOG_DIR / "mcp.log"))


def log_call(tool: str, args: dict, ok: bool, start: float, results: int = 0):
    """Exactly one log line per tool call. TRACE_ID links it back to the API request."""
    _logger.info(json.dumps({
        "time": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "service": "mcp", "request_id": os.getenv("TRACE_ID", "none"), "tool": tool,
        "args": args, "ok": ok, "results": results, "ms": round((time.time() - start) * 1000),
    }))


def load_clinics() -> list:
    return json.loads(CLINICS_FILE.read_text())


def find_clinics(service: str, area: str = "") -> dict:
    start = time.time()
    args = {"service": service, "area": area}
    if not isinstance(service, str) or not service.strip():
        log_call("find_clinics", args, False, start)
        return {"error": "service is required", "hint": f"Use one of: {', '.join(KNOWN_SERVICES)}"}
    service = service.strip().lower()
    if service not in KNOWN_SERVICES:
        log_call("find_clinics", args, False, start)
        return {"error": f"unknown service '{service}'", "hint": f"Use one of: {', '.join(KNOWN_SERVICES)}"}
    area = (area or "").strip().lower()
    if len(area) > 40:
        log_call("find_clinics", args, False, start)
        return {"error": "area is too long", "hint": "Give a town, suburb or county name, e.g. 'Westlands' or 'Nakuru'"}
    matches = []
    for c in load_clinics():
        if service not in c["services"]:
            continue
        if area and area not in c["area"].lower() and area not in c["county"].lower():
            continue
        matches.append({"id": c["id"], "name": c["name"], "area": c["area"], "county": c["county"]})
    log_call("find_clinics", args, True, start, len(matches))
    if not matches:
        return {"clinics": [], "note": f"No AfyaPlus clinic offers '{service}' in '{area or 'any area'}'."}
    return {"clinics": matches}


def get_clinic(clinic_id: int) -> dict:
    start = time.time()
    args = {"clinic_id": clinic_id}
    if isinstance(clinic_id, bool) or not isinstance(clinic_id, int):
        log_call("get_clinic", args, False, start)
        return {"error": "clinic_id must be a whole number", "hint": "Call find_clinics first to get a valid id"}
    for c in load_clinics():
        if c["id"] == clinic_id:
            log_call("get_clinic", args, True, start, 1)
            return {"clinic": c}
    log_call("get_clinic", args, False, start)
    ids = [c["id"] for c in load_clinics()]
    return {"error": f"no clinic with id {clinic_id}", "hint": f"Valid ids are {ids}. Call find_clinics first."}


def clinic_directory() -> str:
    start = time.time()
    text = CLINICS_FILE.read_text()
    log_call("resource:clinics://directory", {}, True, start, len(load_clinics()))
    return text
