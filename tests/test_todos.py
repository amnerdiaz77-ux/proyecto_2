"""Tests de la API de to-do list usando pytest y el TestClient (httpx) de FastAPI."""

from typing import Iterator

import pytest
from fastapi.testclient import TestClient

from src import database
from src.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch) -> Iterator[TestClient]:
    db_file = tmp_path / "test_todos.db"
    monkeypatch.setattr(database, "DB_PATH", db_file)
    with TestClient(app) as test_client:
        yield test_client


def _create_todo(client: TestClient, title: str = "Comprar leche", description: str | None = "2 litros"):
    return client.post("/api/todos", json={"title": title, "description": description})


def test_create_todo(client: TestClient):
    response = _create_todo(client)
    assert response.status_code == 201

    body = response.json()
    assert body["id"] > 0
    assert body["title"] == "Comprar leche"
    assert body["description"] == "2 litros"
    assert body["status"] == "pending"
    assert "created_at" in body
    assert "updated_at" in body


def test_create_todo_without_title_is_rejected(client: TestClient):
    response = client.post("/api/todos", json={"description": "sin título"})
    assert response.status_code == 422


def test_list_todos_empty(client: TestClient):
    response = client.get("/api/todos")
    assert response.status_code == 200
    assert response.json() == []


def test_list_todos_returns_all_and_filters_by_status(client: TestClient):
    first = _create_todo(client, title="Tarea 1").json()
    _create_todo(client, title="Tarea 2")

    client.patch(f"/api/todos/{first['id']}", json={"status": "done"})

    all_response = client.get("/api/todos")
    assert all_response.status_code == 200
    assert len(all_response.json()) == 2

    done_response = client.get("/api/todos", params={"status": "done"})
    assert done_response.status_code == 200
    done_titles = [todo["title"] for todo in done_response.json()]
    assert done_titles == ["Tarea 1"]

    pending_response = client.get("/api/todos", params={"status": "pending"})
    pending_titles = [todo["title"] for todo in pending_response.json()]
    assert pending_titles == ["Tarea 2"]


def test_get_todo_by_id(client: TestClient):
    created = _create_todo(client).json()

    response = client.get(f"/api/todos/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_todo_not_found(client: TestClient):
    response = client.get("/api/todos/999")
    assert response.status_code == 404


def test_update_todo_title_description_and_status(client: TestClient):
    created = _create_todo(client).json()

    response = client.patch(
        f"/api/todos/{created['id']}",
        json={"title": "Nuevo título", "description": "Nueva descripción", "status": "done"},
    )
    assert response.status_code == 200

    body = response.json()
    assert body["title"] == "Nuevo título"
    assert body["description"] == "Nueva descripción"
    assert body["status"] == "done"


def test_update_todo_not_found(client: TestClient):
    response = client.patch("/api/todos/999", json={"title": "No existe"})
    assert response.status_code == 404


def test_update_todo_without_fields_is_rejected(client: TestClient):
    created = _create_todo(client).json()

    response = client.patch(f"/api/todos/{created['id']}", json={})
    assert response.status_code == 400


def test_delete_todo(client: TestClient):
    created = _create_todo(client).json()

    delete_response = client.delete(f"/api/todos/{created['id']}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/api/todos/{created['id']}")
    assert get_response.status_code == 404


def test_delete_todo_not_found(client: TestClient):
    response = client.delete("/api/todos/999")
    assert response.status_code == 404
