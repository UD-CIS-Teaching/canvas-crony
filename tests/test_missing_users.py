from unittest.mock import Mock

import pytest

from canvas import CanvasApi


@pytest.mark.parametrize("missing", ["cohort", "instructor", "group", None])
def test_rehydrate_course_keeps_available_users(missing, caplog):
    staff = {"id": 1, "email": "staff@example.org", "enrollments": []}
    student = {"id": 2, "email": "student@example.org", "enrollments": []}
    course = {
        "id": 42,
        "cohorts": {"Lab": ["STAFF@example.org"]},
        "instructors": ["STAFF@example.org"],
    }
    members = [{"id": 2}]
    if missing == "cohort":
        course["cohorts"]["Lab"].insert(0, "former@example.org")
    elif missing == "instructor":
        course["instructors"].insert(0, "former@example.org")
    elif missing == "group":
        members.insert(0, {"id": 3})

    responses = {
        "": [{"id": 42}],
        "users": [staff, student],
        "groups": [{"id": 7, "name": "Lab"}],
        "groups/7/users": members,
    }
    api = Mock(spec=CanvasApi)
    api.get.side_effect = lambda path, **kwargs: responses.get(path, [])
    result = CanvasApi.rehydrate_course(api, course)

    assert result["cohorts"] == {"Lab": [staff]}
    assert result["staff"] == {1: staff}
    assert result["instructors"] == [staff]
    assert result["group_memberships"] == {"Lab": [student], 7: {2}}
    if missing:
        assert "42" in caplog.text
        assert missing in caplog.text
        assert "former@example.org" not in caplog.text
    else:
        assert not caplog.records
