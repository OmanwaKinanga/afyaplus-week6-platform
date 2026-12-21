"""AfyaPlus MCP server: 2 tools and 1 resource over clinics.json.

Run with the MCP Inspector:  npx @modelcontextprotocol/inspector python -m mcp_server.server
The agent starts it itself over stdio.
"""
from mcp.server.fastmcp import FastMCP

from mcp_server import clinic_tools

mcp = FastMCP("afyaplus-clinics")


@mcp.tool()
def find_clinics(service: str, area: str = "") -> dict:
    """Find AfyaPlus clinics that offer a service, optionally in one area.

    Args:
        service: one of general, maternity, dental, lab, pharmacy, pediatrics,
            immunisation, xray, physiotherapy (lower case).
        area: optional town, suburb or county, e.g. "Westlands", "Nakuru", "Mombasa".
            Leave empty to search every clinic.

    Returns a list of matching clinics (id, name, area, county) or an error with a hint.
    Use get_clinic with an id to get phone, opening hours, SHA and wheelchair details.
    """
    return clinic_tools.find_clinics(service, area)


@mcp.tool()
def get_clinic(clinic_id: int) -> dict:
    """Get full details for one AfyaPlus clinic.

    Args:
        clinic_id: the whole-number id returned by find_clinics.

    Returns name, area, county, phone, services, open_hours, accepts_sha (SHA cover accepted)
    and wheelchair_access, or an error with a hint if the id does not exist.
    """
    return clinic_tools.get_clinic(clinic_id)


@mcp.resource("clinics://directory")
def clinic_directory() -> str:
    """The full AfyaPlus clinic directory as JSON (all clinics and every field)."""
    return clinic_tools.clinic_directory()


if __name__ == "__main__":
    mcp.run()
