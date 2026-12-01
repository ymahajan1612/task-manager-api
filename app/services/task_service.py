
from datetime import datetime, timezone

from app.database_models import Task, User
from app.exceptions import TaskNotFoundError, TaskForbiddenError, InvalidTaskError
from app.schemas import TaskStatus

from app.repositories.task_repository import TaskRepository

class TaskService:
    def __init__(self, task_repository: TaskRepository):
        self.task_repository = task_repository

    def update_task(self, user_id, task_id, updated_task):
        task = self.get_task_by_id(user_id, task_id)

        updated_data = updated_task.model_dump(exclude_unset=True)

        # Validate all supplied fields before modifying the ORM object
        if "title" in updated_data:
            title = updated_data["title"]
            if title is None or not title.strip():
                raise InvalidTaskError("A task title must be a non-empty string")

        if "status" in updated_data:
            if updated_data["status"] is None:
                raise InvalidTaskError("A task status cannot be null")

        # Apply changes
        if "title" in updated_data:
            task.title = updated_data["title"]

        if "description" in updated_data:
            task.description = updated_data["description"]

        if "due_date" in updated_data:
            task.due_date = updated_data["due_date"]

        if "status" in updated_data:
            old_status = task.status
            new_status = updated_data["status"]

            task.status = new_status

            if old_status != TaskStatus.DONE and new_status == TaskStatus.DONE:
                task.completed_at = datetime.now(timezone.utc)

            elif old_status == TaskStatus.DONE and new_status != TaskStatus.DONE:
                task.completed_at = None

        task.updated_at = datetime.now(timezone.utc)

        updated_task = self.task_repository.update_task(task)

        return updated_task


    def create_task(self, user_id, task):
        new_task = Task(
            title=task.title,
            description=task.description,
            user_id=user_id,
            due_date=task.due_date
        )

        created_task = self.task_repository.create_task(new_task)
        return created_task

    def get_task_by_id(self, user_id, task_id):
        task = self.task_repository.get_task_by_id(task_id)

        if not task:
            raise TaskNotFoundError("Task not found")

        if task.user_id != user_id:
            raise TaskForbiddenError("You are not allowed to access this task")

        return task


    def delete_task(self, user_id, task_id):
        task = self.get_task_by_id(user_id, task_id)

        self.task_repository.delete_task(task)


    def list_tasks(
        self,
        user_id,
        status=None,
        due_before=None,
        due_after=None,
        limit=20,
        offset=0
    ):
        tasks = self.task_repository.get_tasks_by_user_id(
            user_id=user_id,
            status=status,
            due_before=due_before,
            due_after=due_after,
            limit=limit,
            offset=offset
        )

        return tasks