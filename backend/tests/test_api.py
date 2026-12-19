from datetime import datetime, timezone

def create_task(client, **overrides):
    payload = {
        "title": "Prepare release notes",
        "description": "Summarize the release",
        "priority": "high",
        "status": "pending",
        "category": "Engineering",
        "tags": ["release", "documentation"],
    }
    payload.update(overrides)
    return client.post("/api/tasks/", json=payload)


def test_health_and_root_endpoints(client):
    root = client.get("/")
    health = client.get("/health")

    assert root.status_code == 200
    assert root.json()["status"] == "running"
    assert health.status_code == 200
    assert health.json()["status"] == "healthy"


def test_task_create_list_detail_and_filter(client):
    created = create_task(client)
    assert created.status_code == 201
    task = created.json()
    assert task["title"] == "Prepare release notes"
    assert task["tags"] == ["release", "documentation"]
    assert task["priority"] == "high"

    listed = client.get("/api/tasks/")
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["id"] == task["id"]

    filtered = client.get("/api/tasks/?priority=high&category=Engineering")
    assert filtered.status_code == 200
    assert [item["id"] for item in filtered.json()] == [task["id"]]

    detail = client.get(f"/api/tasks/{task['id']}")
    assert detail.status_code == 200
    assert detail.json()["title"] == task["title"]


def test_task_update_complete_and_delete(client):
    created = create_task(client)
    task_id = created.json()["id"]

    updated = client.put(
        f"/api/tasks/{task_id}",
        json={"title": "Publish release notes", "priority": "urgent"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Publish release notes"
    assert updated.json()["priority"] == "urgent"

    completed = client.patch(f"/api/tasks/{task_id}/complete")
    assert completed.status_code == 200
    assert completed.json()["status"] == "completed"
    assert completed.json()["completed_at"] is not None

    deleted = client.delete(f"/api/tasks/{task_id}")
    assert deleted.status_code == 204
    missing = client.get(f"/api/tasks/{task_id}")
    assert missing.status_code == 404


def test_dashboard_stats_and_activity_history(client):
    created = create_task(client)
    task_id = created.json()["id"]
    client.patch(f"/api/tasks/{task_id}/complete")

    stats = client.get("/api/stats/dashboard")
    assert stats.status_code == 200
    assert stats.json()["total_tasks"] == 1
    assert stats.json()["completed_tasks"] == 1
    assert stats.json()["completion_rate"] == 100.0

    history = client.get("/api/history/")
    assert history.status_code == 200
    assert any(item["action"] == "created" for item in history.json())
    assert any(item["action"] == "completed" for item in history.json())


def test_task_validation_and_missing_task(client):
    invalid = client.post("/api/tasks/", json={"title": ""})
    assert invalid.status_code == 422

    missing = client.get("/api/tasks/99999")
    assert missing.status_code == 404


def test_chat_ignores_caller_supplied_user_id(client, monkeypatch):
    from app.routers import chatbot

    captured = {}

    async def fake_process_chat_message(message, db, user_id):
        captured["message"] = message
        captured["user_id"] = user_id
        return {"reply": "ok", "mode": "fallback"}

    monkeypatch.setattr(chatbot, "process_chat_message", fake_process_chat_message)
    response = client.post(
        "/api/chat/",
        json={"message": "hello", "user_id": "another-user"},
    )

    assert response.status_code == 200
    assert captured == {"message": "hello", "user_id": "demo_user"}


def test_production_startup_fails_closed_without_explicit_demo_opt_in(monkeypatch):
    import pytest
    from app.main import validate_deployment_mode

    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("ALLOW_INSECURE_DEMO_IN_PRODUCTION", raising=False)

    with pytest.raises(RuntimeError, match="no server-side authentication or tenant isolation"):
        validate_deployment_mode()


def test_production_demo_requires_explicit_opt_in(monkeypatch):
    from app.main import validate_deployment_mode

    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("ALLOW_INSECURE_DEMO_IN_PRODUCTION", "true")

    validate_deployment_mode()



def test_date_based_suggestions_and_chat_handle_sqlite_naive_datetimes(client, monkeypatch):
    from app.services import ai_service

    due_today = datetime.now(timezone.utc).replace(
        tzinfo=None, hour=23, minute=59, second=59, microsecond=0
    )
    created = create_task(client, due_date=due_today.isoformat())
    assert created.status_code == 201

    suggestions = client.get("/api/stats/suggestions")
    assert suggestions.status_code == 200
    assert any(item["type"] == "priority" for item in suggestions.json())
    assert any("Due Today" in item["title"] for item in suggestions.json())

    # Exercise the rule-based path without depending on an external API key.
    monkeypatch.setattr(ai_service, "OPENAI_API_KEY", "")
    chat = client.post("/api/chat/", json={"message": "what should I do today?"})
    assert chat.status_code == 200
    assert chat.json()["action"] == "suggestions"
    assert "Due Today" in chat.json()["reply"]


def test_task_creation_rolls_back_when_activity_logging_fails(client, monkeypatch):
    import pytest
    from app.services import task_service

    def fail_activity(*args, **kwargs):
        raise RuntimeError("simulated activity log failure")

    monkeypatch.setattr(task_service, "log_activity", fail_activity)

    with pytest.raises(RuntimeError, match="simulated activity log failure"):
        create_task(client)

    assert client.get("/api/tasks/").json() == []
    assert client.get("/api/history/").json() == []


def test_task_update_rolls_back_when_activity_logging_fails(client, monkeypatch):
    import pytest
    from app.services import task_service

    created = create_task(client)
    task_id = created.json()["id"]

    def fail_activity(*args, **kwargs):
        raise RuntimeError("simulated activity log failure")

    monkeypatch.setattr(task_service, "log_activity", fail_activity)

    with pytest.raises(RuntimeError, match="simulated activity log failure"):
        client.put(f"/api/tasks/{task_id}", json={"title": "Must not persist"})

    current = client.get(f"/api/tasks/{task_id}")
    assert current.status_code == 200
    assert current.json()["title"] == "Prepare release notes"
    history = client.get("/api/history/").json()
    assert len(history) == 1
    assert history[0]["action"] == "created"
