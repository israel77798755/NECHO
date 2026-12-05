
from uuid import UUID

from backend.routers import chat as chat_router


def test_chat_returns_ai_response(client, monkeypatch):
    def fake_get_ai_response(message, conversation_id):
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
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["reply"] == "Hello! I am NECHO."
    assert UUID(data["conversation_id"])


def test_chat_generates_conversation_id(client, monkeypatch):
    def fake_get_ai_response(message, conversation_id):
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
        }
    )

    data = response.json()

    conversation_id = UUID(data["conversation_id"])

    assert conversation_id is not None


def test_chat_continues_existing_conversation(client, monkeypatch):
    received_ids = []

    def fake_get_ai_response(message, conversation_id):
        received_ids.append(conversation_id)
        return "I remember our conversation."

    monkeypatch.setattr(
        chat_router,
        "get_ai_response",
        fake_get_ai_response
    )

    conversation_id = "d2229542-245f-411a-9d09-531b1fae4f1c"

    response = client.post(
        "/api/chat",
        json={
            "message": "What did we discuss?",
            "conversation_id": conversation_id
        }
    )

    assert response.status_code == 200

    assert received_ids == [conversation_id]

    assert response.json()["conversation_id"] == conversation_id


def test_chat_rejects_empty_message(client):
    response = client.post(
        "/api/chat",
        json={
            "message": ""
        }
    )

    assert response.status_code == 422


def test_chat_rejects_message_over_4000_characters(client):
    response = client.post(
        "/api/chat",
        json={
            "message": "a" * 4001
        }
    )

    assert response.status_code == 422
