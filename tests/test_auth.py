def test_current_user_requires_authentication(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_unauthenticated_user_cannot_access_admin_dashboard(client):
    response = client.get("/auth/admin/dashboard")
    assert response.status_code == 401
def test_user_registration(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "StrongPassword123!"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "newuser@example.com"


def test_duplicate_registration(client):
    user_data = {
        "email": "duplicate@example.com",
        "password": "StrongPassword123!"
    }

    client.post("/auth/register", json=user_data)

    response = client.post("/auth/register", json=user_data)

    assert response.status_code == 409


def test_user_login(client):
    user_data = {
        "email": "loginuser@example.com",
        "password": "StrongPassword123!"
    }

    client.post("/auth/register", json=user_data)

    response = client.post("/auth/login", json=user_data)

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert "access_token" in response.json()


def test_login_with_wrong_password(client):
    user_data = {
        "email": "wrongpass@example.com",
        "password": "StrongPassword123!"
    }

    client.post("/auth/register", json=user_data)

    response = client.post(
        "/auth/login",
        json={
            "email": user_data["email"],
            "password": "IncorrectPassword123!"
        }
    )

    assert response.status_code == 401
def test_authenticated_user_can_access_me(client):
    user_data = {
        "email": "verified@example.com",
        "password": "StrongPassword123!"
    }

    client.post("/auth/register", json=user_data)

    login_response = client.post("/auth/login", json=user_data)
    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == user_data["email"]
def test_student_cannot_access_admin_dashboard(client):
    user_data = {
        "email": "student@example.com",
        "password": "StrongPassword123!"
    }

    client.post("/auth/register", json=user_data)

    login_response = client.post("/auth/login", json=user_data)
    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403
    assert response.json()["error"] == "Admin access required"