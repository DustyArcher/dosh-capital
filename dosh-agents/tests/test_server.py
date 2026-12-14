from conftest import PNG
from fastapi import Request
from fastapi.testclient import TestClient

from server import create_app, current_member


def client_for(deps, member="D000"):
    app = create_app(deps)
    if member:
        def fake_login(request: Request) -> str:
            return member
        app.dependency_overrides[current_member] = fake_login
    return TestClient(app)


def test_must_be_logged_in(deps):
    c = client_for(deps, member=None)
    assert c.post("/api/chart-check", files={"image": ("c.png", PNG, "image/png")}).status_code == 401
    assert c.get("/api/chart-check/scorecard").status_code == 401


def test_upload_and_history(deps):
    c = client_for(deps)
    r = c.post("/api/chart-check", files={"image": ("c.png", PNG, "image/png")})
    assert r.status_code == 200 and r.json()["risk"]["lots"] == 0.33
    h = c.get("/api/chart-check/history").json()["checks"]
    assert len(h) == 1 and h[0]["symbol"] == "EURUSD"
    assert c.get("/api/chart-check/scorecard").json()["last"] == 0      # nothing finished yet


def test_wrong_file_type_is_refused(deps):
    c = client_for(deps)
    r = c.post("/api/chart-check", files={"image": ("c.png", b"<svg/>", "image/png")})
    assert r.status_code == 400 and "PNG, JPG or WebP" in r.json()["detail"]


def test_members_never_see_each_others_checks(deps):
    client_for(deps, "D000").post("/api/chart-check", files={"image": ("c.png", PNG, "image/png")})
    assert client_for(deps, "D001").get("/api/chart-check/history").json()["checks"] == []
