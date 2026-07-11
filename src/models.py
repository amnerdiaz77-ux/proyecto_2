"""Modelos Pydantic para validación de entrada/salida de la API."""

from typing import Literal, Optional

from pydantic import BaseModel, Field

TodoStatus = Literal["pending", "done"]


class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    status: Optional[TodoStatus] = None


class TodoOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    status: TodoStatus
    created_at: str
    updated_at: str
