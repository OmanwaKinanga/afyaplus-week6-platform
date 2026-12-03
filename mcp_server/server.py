"""MCP server exposing AfyaPlus clinic data.

Tools:
  - find_clinic(area, service)  -> matching clinics
  - get_clinic(id)               -> one clinic's details
Resource:
  - clinics://all                -> full clinic list

Run: python server.py   (stdio transport, for Claude Desktop / MCP clients)
"""
import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP

BASE = Path(__file__).parent
CLINICS_FILE = BASE.parent / "clinics.json"

mcp = FastMCP("afyaplus-clinics")


def load_clinics():
    return json.loads(CLINICS_FILE.read_text())


@mcp.tool()
def find_clinic(area: str = "", service: str = "") -> str:
    """Find AfyaPlus clinics matching an area and/or service.

    Args:
        area: suburb name, e.g. "Westlands" (optional)
        service: service needed, e.g. "dental" (optional)
    """
    clinics = load_clinics()
    results = []
    for c in clinics:
        if area and area.lower() not in c["area"].lower() and area.lower() not in c["name"].lower():
            continue
        if service and service.lower() not in [s.lower() for s in c["services"]]:
            continue
        results.append(c)
    if not results:
        return "No clinics matched. Try a different area or service."
    return json.dumps(results, indent=2)


@mcp.tool()
def get_clinic(clinic_id: int) -> str:
    """Get full details for one clinic by its id."""
    for c in load_clinics():
        if c["id"] == clinic_id:
            return json.dumps(c, indent=2)
    return f"No clinic with id {clinic_id}."


@mcp.resource("clinics://all")
def all_clinics() -> str:
    """Full list of AfyaPlus clinics."""
    return CLINICS_FILE.read_text()


if __name__ == "__main__":
    mcp.run()
