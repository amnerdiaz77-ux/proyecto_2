"""API REST de lista de tareas (to-do list) con FastAPI."""

import sqlite3
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from starlette import status as http_status

from src import database
from src.models import TodoCreate, TodoOut, TodoStatus, TodoUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.init_db()
    yield


app = FastAPI(title="To-Do List API", lifespan=lifespan)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Manejo centralizado de cualquier error no controlado explícitamente."""
    return JSONResponse(
        status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )


def _row_to_todo(row: sqlite3.Row) -> TodoOut:
    return TodoOut(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        status=row["status"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def _get_todo_row_or_404(conn: sqlite3.Connection, todo_id: int) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    if row is None:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=f"Todo {todo_id} not found",
        )
    return row


@app.get("/api/todos", response_model=list[TodoOut])
def list_todos(status: Optional[TodoStatus] = Query(default=None)) -> list[TodoOut]:
    conn = database.get_connection()
    try:
        if status is not None:
            rows = conn.execute(
                "SELECT * FROM todos WHERE status = ? ORDER BY id", (status,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM todos ORDER BY id").fetchall()
        return [_row_to_todo(row) for row in rows]
    finally:
        conn.close()


@app.get("/api/todos/{todo_id}", response_model=TodoOut)
def get_todo(todo_id: int) -> TodoOut:
    conn = database.get_connection()
    try:
        row = _get_todo_row_or_404(conn, todo_id)
        return _row_to_todo(row)
    finally:
        conn.close()


@app.post("/api/todos", response_model=TodoOut, status_code=http_status.HTTP_201_CREATED)
def create_todo(payload: TodoCreate) -> TodoOut:
    conn = database.get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO todos (title, description) VALUES (?, ?)",
            (payload.title, payload.description),
        )
        conn.commit()
        row = _get_todo_row_or_404(conn, cursor.lastrowid)
        return _row_to_todo(row)
    finally:
        conn.close()


@app.patch("/api/todos/{todo_id}", response_model=TodoOut)
def update_todo(todo_id: int, payload: TodoUpdate) -> TodoOut:
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="No fields provided to update",
        )

    conn = database.get_connection()
    try:
        _get_todo_row_or_404(conn, todo_id)

        assignments = ", ".join(f"{field} = ?" for field in updates)
        values = [*updates.values(), todo_id]
        conn.execute(
            f"UPDATE todos SET {assignments}, updated_at = datetime('now') WHERE id = ?",
            values,
        )
        conn.commit()

        row = _get_todo_row_or_404(conn, todo_id)
        return _row_to_todo(row)
    finally:
        conn.close()


@app.delete("/api/todos/{todo_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int) -> None:
    conn = database.get_connection()
    try:
        _get_todo_row_or_404(conn, todo_id)
        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        conn.commit()
    finally:
        conn.close()
