
def get_auth_headers(client):
    email = "profile_test@example.com"
    password = "StrongPassword123!"

    client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def test_create_student_profile(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/students/me",
        headers=headers,
        json={
            "name": "Test Student",
            "department": "Information Science",
            "current_year": 3,
            "age": 22
        }
    )

    assert response.status_code == 201
    assert response.json()["student"]["name"] == "Test Student"


def test_get_student_profile(client):
    headers = get_auth_headers(client)

    client.post(
        "/students/me",
        headers=headers,
        json={
            "name": "Test Student",
            "department": "Information Science",
            "current_year": 3,
            "age": 22
        }
    )

    response = client.get(
        "/students/me",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Test Student"


def test_create_duplicate_student_profile(client):
    headers = get_auth_headers(client)

    profile = {
        "name": "Test Student",
        "department": "Information Science",
        "current_year": 3,
        "age": 22
    }

    client.post("/students/me", headers=headers, json=profile)

    response = client.post(
        "/students/me",
        headers=headers,
        json=profile
    )

    assert response.status_code == 409


def test_student_profile_requires_authentication(client):
    response = client.get("/students/me")

    assert response.status_code == 401


def test_student_profile_not_found(client):
    headers = get_auth_headers(client)

    response = client.get(
        "/students/me",
        headers=headers
    )

    assert response.status_code == 404
