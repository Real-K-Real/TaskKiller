from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator

Priority = Literal["Низкий", "Средний", "Высокий"]
Status = Literal["Новая", "В работе", "Выполнена"]

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    deadline: date
    priority: Priority
    status: Status = "Новая"

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Название задачи не может быть пустым")
        return value

class TaskUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    deadline: date
    priority: Priority
    status: Status
    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Название задачи не может быть пустым")
        return value
