from sqlalchemy import select
from app.database_models import Task, User
from sqlalchemy.orm import Session

class TaskRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_task_by_id(self, task_id) -> Task | None:
        return self.db.get(Task, task_id)

    def get_tasks_by_user_id(self, user_id, status, due_before, due_after, limit, offset) -> list[Task]:
        stmt = (select(Task, User.email)
                .join(User, Task.user_id == User.id)
                .where(Task.user_id == user_id))

        if status is not None:
            stmt = stmt.where(Task.status == status)

        if due_before is not None:
            stmt = stmt.where(Task.due_date <= due_before)

        if due_after is not None:
            stmt = stmt.where(Task.due_date >= due_after)

        stmt = (
            stmt
            .order_by(Task.created_at.desc(), Task.id.desc())
            .offset(offset)
            .limit(limit)
        )

        return self.db.execute(stmt).all()

    def create_task(self, task: Task) -> Task:
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def update_task(self, task: Task) -> Task:
        self.db.commit()
        self.db.refresh(task)
        return task

    def delete_task(self, task: Task) -> None:
        self.db.delete(task)
        self.db.commit()
