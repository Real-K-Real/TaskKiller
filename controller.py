from datetime import date
import sqlite3
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException

from database import get_db
from schemas import TaskCreate, TaskUpdate
from models import Task
import repository


router = APIRouter(
    prefix="/api/tasks",
    tags=["Tasks"]
)

@router.get("/")
def get_tasks(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
    db: sqlite3.Connection = Depends(get_db)
):

    if status and status not in ["Новая", "В работе", "Выполнена"]:
        raise HTTPException(
            status_code=400,
            detail="Некорректный статус"
        )

    if priority and priority not in ["Низкий", "Средний", "Высокий"]:
        raise HTTPException(
            status_code=400,
            detail="Некорректный приоритет"
        )

    tasks = repository.get_all_tasks(
        db,
        status,
        priority,
        search
    )

    return tasks

@router.post("/", status_code=201)
def create_task(
    task_data: TaskCreate,
    db: sqlite3.Connection = Depends(get_db)
):

    if task_data.deadline < date.today():
        raise HTTPException(
            status_code=400,
            detail="Срок выполнения не может быть в прошлом"
        )

    task = Task(
        id=0,
        title=task_data.title,
        description=task_data.description,
        deadline=task_data.deadline,
        priority=task_data.priority,
        status=task_data.status
    )

    task_id = repository.create_task(db, task)

    return {
        "message": "Задача успешно создана",
        "id": task_id
    }

@router.put("/{task_id}")
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: sqlite3.Connection = Depends(get_db)
):

    if task_data.deadline < date.today():
        raise HTTPException(
            status_code=400,
            detail="Срок выполнения не может быть в прошлом"
        )

    task = Task(
        id=task_id,
        title=task_data.title,
        description=task_data.description,
        deadline=task_data.deadline,
        priority=task_data.priority,
        status=task_data.status
    )

    success = repository.update_task(db, task_id, task)

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Задача не найдена"
        )

    return {"message": "Задача успешно обновлена"}

@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    db: sqlite3.Connection = Depends(get_db)
):

    success = repository.delete_task(db, task_id)

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Задача не найдена"
        )

    return {"message": "Задача успешно удалена"}
