"""Unit tests for the MCP tool functions, including deliberate invalid calls."""
from mcp_server import clinic_tools as t


def test_find_dental_in_nairobi():
    out = t.find_clinics("dental", "Nairobi")
    assert [c["name"] for c in out["clinics"]] == ["AfyaPlus Westlands", "AfyaPlus Karen"]


def test_find_is_case_insensitive():
    assert t.find_clinics("  Maternity ", "thika")["clinics"][0]["id"] == 6


def test_find_no_match_is_data_not_crash():
    out = t.find_clinics("xray", "Mombasa")
    assert out["clinics"] == [] and "No AfyaPlus clinic" in out["note"]


def test_invalid_service_returns_error_with_hint():
    out = t.find_clinics("cardiology")
    assert out["error"] == "unknown service 'cardiology'" and "dental" in out["hint"]


def test_empty_service_returns_error():
    assert t.find_clinics("")["error"] == "service is required"


def test_get_clinic_ok():
    assert t.get_clinic(4)["clinic"]["name"] == "AfyaPlus CBD"


def test_get_clinic_unknown_id():
    out = t.get_clinic(99)
    assert out["error"] == "no clinic with id 99" and "find_clinics" in out["hint"]


def test_get_clinic_wrong_type():
    assert t.get_clinic("four")["error"] == "clinic_id must be a whole number"


def test_resource_lists_all_clinics():
    assert '"AfyaPlus Nyali"' in t.clinic_directory()
