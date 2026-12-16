import importlib.util
import json
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
spec = importlib.util.spec_from_file_location("budget_validator", SCRIPTS / "validate_udyam_times_budget.py")
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

def snapshot():
    return json.loads(validator.DEFAULT.read_text(encoding="utf-8-sig"))

def test_reviewed_snapshot():
    data = snapshot()
    assert validator.validate(data) == []
    assert len(data["editions"]) == 3
    assert sum(len(e["announcements"]) for e in data["editions"]) == 4

def test_reject_units_and_incomparable_years():
    data = snapshot()
    a = data["editions"][0]["allocations"][0]
    a["unit"] = "USD"
    a["previous_year"] = "2022-23"
    assert validator.validate(data)

def test_reject_unverified_state_claims_and_unsafe_links():
    data = snapshot()
    data["editions"][2]["allocations"] = data["editions"][0]["allocations"]
    data["editions"][0]["documents"][0]["url"] = "javascript:alert(1)"
    assert validator.validate(data)

def test_policy_status_requires_evidence():
    data = snapshot()
    data["editions"][0]["announcements"][0]["status"] = "operational"
    assert validator.validate(data)
