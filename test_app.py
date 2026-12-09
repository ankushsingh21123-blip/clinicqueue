import pytest
from app import create_app


@pytest.fixture
def c(tmp_path):
    return create_app(str(tmp_path / "t.db")).test_client()


def add(c, name="Asha"):
    return c.post("/api/patients", json={"name": name})


def test_health_and_page(c):
    assert c.get("/api/health").json["service"] == "clinicqueue"
    assert b"ClinicQueue" in c.get("/").data


def test_tokens_increment(c):
    assert add(c).json["token"] == 1
    assert add(c, "Ravi").json["token"] == 2


def test_name_validation(c):
    assert add(c, "").status_code == 400
    assert add(c, "x" * 41).status_code == 400


def test_queue_order_and_estimates(c):
    add(c, "Asha")
    add(c, "Ravi")
    q = c.get("/api/queue").json
    assert q["waiting_count"] == 2
    assert [w["name"] for w in q["waiting"]] == ["Asha", "Ravi"]
    assert [w["estimated_wait_minutes"] for w in q["waiting"]] == [0, 8]


def test_call_next(c):
    add(c, "Asha")
    add(c, "Ravi")
    q = c.post("/api/queue/next").json
    assert q["called"]["token"] == 1 and q["served_today"] == 1 and q["waiting_count"] == 1
    assert c.post("/api/queue/next").json["called"]["token"] == 2
    assert c.post("/api/queue/next").status_code == 404


def test_reset_day(c):
    add(c)
    c.post("/api/queue/next")
    q = c.post("/api/queue/reset").json
    assert q["waiting_count"] == 0 and q["served_today"] == 0
    assert add(c).json["token"] == 1


def test_remove_waiting_only(c):
    add(c)
    add(c, "Ravi")
    pid = 1
    assert c.delete(f"/api/patients/{pid}").status_code == 200
    assert c.delete(f"/api/patients/{pid}").status_code == 404
