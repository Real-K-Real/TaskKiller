import sqlite3
from typing import Optional

from models import Task

def row_to_task(row):
    return Task(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        deadline=row["deadline"],
        priority=row["priority"],
        status=row["status"]
    )

def get_all_tasks(
        db: sqlite3.Connection,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        search: Optional[str] = None
):
    query = "SELECT * FROM tasks WHERE 1=1"
    parameters = []
    if status:
        query += " AND status = ?"
        parameters.append(status)
    if priority:
        query += " AND priority = ?"
        parameters.append(priority)
    if search:
        query += " AND title LIKE ?"
        parameters.append(f"%{search}%")

    query += """
        ORDER BY
            CASE WHEN status = 'Выполнена' THEN 1 ELSE 0 END,
            deadline ASC,
            id DESC
    """
    cursor = db.execute(query, parameters)
    rows = cursor.fetchall()
    return [row_to_task(row) for row in rows]

def get_task_by_id(db: sqlite3.Connection, task_id: int):
    cursor = db.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,)
    )
    row = cursor.fetchone()
    if row is None:
        return None
    return row_to_task(row)

def create_task(db: sqlite3.Connection, task: Task):
    cursor = db.execute("""
        INSERT INTO tasks 
        (title, description, deadline, priority, status)
        VALUES (?, ?, ?, ?, ?)
    """, (
        task.title,
        task.description,
        str(task.deadline),
        task.priority,
        task.status
    ))
    return cursor.lastrowid

def update_task(db: sqlite3.Connection, task_id: int, task: Task):
    cursor = db.execute(""" 
    UPDATE tasks
    SET title = ?, 
        description = ?, 
        deadline = ?, 
        priority = ?, 
        status = ?
    WHERE id = ?
    """, (
        task.title,
        task.description,
        str(task.deadline),
        task.priority,
        task.status,
        task_id
    ))
    return cursor.rowcount > 0

def delete_task(db: sqlite3.Connection, task_id: int):
    cursor = db.execute("""
        DELETE FROM tasks WHERE id = ?
    """, (task_id,))
    return cursor.rowcount > 0