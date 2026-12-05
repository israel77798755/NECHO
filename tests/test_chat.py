
import pytest
from uuid import UUID

from backend.routers import chat as chat_router


@pytest.fixture
def auth_headers(client):
    # Create a test account
    user_data = {
        "email": "chatstudent@example.com",
        "password": "StrongPassword123!"
    }

    client.post(
        "/auth/register",
        json=user_data
    )

    # Log in to obtain an access token
    login_response = client.post(
        "/auth/login",
        json=user_data
    )

    token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def test_chat_requires_authentication(client):
    response = client.post(
        "/api/chat",
        json={
            "message": "Hello NECHO."
        }
    )

    assert response.status_code == 401


def test_chat_returns_ai_response(client, auth_headers, monkeypatch):
    def fake_get_ai_response(
    message,
    conversation_id,
    student_context=None
):
        return "Hello! I am NECHO."

    monkeypatch.setattr(
        chat_router,
        "get_ai_response",
        fake_get_ai_response
    )

    response = client.post(
        "/api/chat",
        json={
            "message": "Hello NECHO."
        },
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["reply"] == "Hello! I am NECHO."
    assert UUID(data["conversation_id"])


def test_chat_generates_conversation_id(client, auth_headers, monkeypatch):
    def fake_get_ai_response(
    message,
    conversation_id,
    student_context=None
):
        return "Hello!"

    monkeypatch.setattr(
        chat_router,
        "get_ai_response",
        fake_get_ai_response
    )

    response = client.post(
        "/api/chat",
        json={
            "message": "Hello."
        },
        headers=auth_headers
    )

    data = response.json()

    conversation_id = UUID(data["conversation_id"])

    assert conversation_id is not None


def test_chat_continues_existing_conversation(
    client,
    auth_headers,
    monkeypatch
):
    received_ids = []

    def fake_get_ai_response(message, conversation_id, student_context=None):
        received_ids.append(conversation_id)
        return "I remember our conversation."

    monkeypatch.setattr(
        chat_router,
        "get_ai_response",
        fake_get_ai_response
    )

    conversation_id = "d2229542-245f-411a-9d09-531b1fae4f1c"

    user_response = client.get(
        "/auth/me",
        headers=auth_headers
    )

    user_id = user_response.json()["id"]

    response = client.post(
        "/api/chat",
        json={
            "message": "What did we discuss?",
            "conversation_id": conversation_id
        },
        headers=auth_headers
    )

    assert response.status_code == 200

    expected_thread_id = (
        f"user_{user_id}_conversation_{conversation_id}"
    )

    assert received_ids == [expected_thread_id]

    assert response.json()["conversation_id"] == conversation_id


def test_chat_rejects_empty_message(client, auth_headers):
    response = client.post(
        "/api/chat",
        json={
            "message": ""
        },
        headers=auth_headers
    )

    assert response.status_code == 422


def test_chat_rejects_message_over_4000_characters(
    client,
    auth_headers
):
    response = client.post(
        "/api/chat",
        json={
            "message": "a" * 4001
        },
        headers=auth_headers
    )

    assert response.status_code == 422
def test_chat_passes_student_profile_to_ai(
    client,
    auth_headers,
    monkeypatch
):
    received_context = {}

    def fake_get_ai_response(
        message,
        conversation_id,
        student_context=None
    ):
        received_context["student_context"] = student_context
        return "Personalized career guidance."

    monkeypatch.setattr(
        chat_router,
        "get_ai_response",
        fake_get_ai_response
    )

    # Create the logged-in user's student profile
    profile_response = client.post(
        "/students/me",
        headers=auth_headers,
        json={
            "name": "Test Student",
            "department": "Information Science",
            "current_year": 3,
            "age": 22
        }
    )

    assert profile_response.status_code == 201

    # Send a message to NECHO
    response = client.post(
        "/api/chat",
        headers=auth_headers,
        json={
            "message": "Help me choose an AI career."
        }
    )

    assert response.status_code == 200

    # Verify that the student's information reached the AI service
    context = received_context["student_context"]

    assert "Test Student" in context
    assert "Information Science" in context
    assert "Academic year: 3" in context