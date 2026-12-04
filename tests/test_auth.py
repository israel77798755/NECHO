from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_current_user_requires_authentication():
    response = client.get("/auth/me")

    assert response.status_code == 401
def test_student_cannot_access_admin_dashboard():
    response = client.get("/auth/admin/dashboard")

    assert response.status_code == 401