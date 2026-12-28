import json
from pathlib import Path

import pytest

ADDRESS_FIELDS = ("live_url", "health_endpoint", "repo_url", "ci_run_url", "demo_video_url")


@pytest.fixture(scope="module")
def submission():
    path = Path(__file__).resolve().parents[1] / "SUBMISSION.json"
    return json.loads(path.read_text(encoding="utf-8"))


def test_required_fields(submission):
    required = {
        "project_name",
        *ADDRESS_FIELDS,
        "demo_timestamps",
        "tech_stack",
        "ai_tools_used",
        "team_members",
    }
    assert required <= submission.keys()


def test_team_members(submission):
    members = submission["team_members"]
    assert len(members) == 5
    for member in members:
        for field in ("name", "student_id", "github_username", "role"):
            assert member[field].strip(), field
    usernames = {member["github_username"].strip().lower() for member in members}
    assert len(usernames) == len(members)


@pytest.mark.parametrize("field", ADDRESS_FIELDS)
def test_address_is_not_local(submission, field):
    address = submission[field].lower()
    assert "localhost" not in address
    assert "127.0.0.1" not in address
