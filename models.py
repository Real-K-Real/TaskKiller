from dataclasses import dataclass
from datetime import date

@dataclass
class Task:
    id: int
    title: str
    description: str
    deadline: date
    priority: int
    status: str