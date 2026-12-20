
from app.services import task_service 
from app.schemas import TaskUpdate, TaskCreate, TaskStatus
from app.database_models import Task
from datetime import datetime, timezone, date, timedelta
from uuid import uuid4
import pytest

from app.exceptions import TaskNotFoundError, TaskForbiddenError, InvalidTaskError

def test_create_task_success(sample_task, task_service_with_mock_repo, mock_task_repository):
    user_id = uuid4()
    task_create = TaskCreate(**sample_task)
    result = task_service_with_mock_repo.create_task(user_id, task_create)

    mock_task_repository.create_task.assert_called_once()
    result = mock_task_repository.create_task.call_args[0][0]

    assert result.title == sample_task["title"]
    assert result.description == sample_task["description"]
    assert result.due_date == datetime.strptime(sample_task["due_date"], "%Y-%m-%d").date()
    assert result.user_id == user_id
    assert result.completed_at is None


def test_get_task_by_id_success(sample_task, mock_task_repository, task_service_with_mock_repo):
    user_id = uuid4()
    task = Task(
        id=uuid4(),
        title=sample_task["title"],
        description=sample_task["description"],
        due_date=date.fromisoformat("2026-09-30"),
        user_id=user_id
    )

    mock_task_repository.get_task_by_id.return_value = task
    result = task_service_with_mock_repo.get_task_by_id(user_id, task.id)

    mock_task_repository.get_task_by_id.assert_called_once_with(task.id)

    assert result.id == task.id
    assert result.title == sample_task["title"]
    assert result.description == sample_task["description"]
    assert result.due_date == datetime.strptime(sample_task["due_date"], "%Y-%m-%d").date()
    assert result.user_id == user_id

def test_get_task_by_id_not_found(task_service_with_mock_repo, mock_task_repository):
    task_id = uuid4()
    user_id = uuid4()

    mock_task_repository.get_task_by_id.return_value = None
    with pytest.raises(TaskNotFoundError):
        task_service_with_mock_repo.get_task_by_id(user_id, task_id)

def test_get_task_by_id_forbidden(sample_task, task_service_with_mock_repo, mock_task_repository):
    user_id = uuid4()
    other_user_id = uuid4()
    task = Task(
        id=uuid4(),
        title=sample_task["title"],
        description=sample_task["description"],
        due_date=sample_task["due_date"],
        user_id=user_id
    )

    mock_task_repository.get_task_by_id.return_value = task

    with pytest.raises(TaskForbiddenError):
        task_service_with_mock_repo.get_task_by_id(other_user_id, task.id)

    mock_task_repository.get_task_by_id.assert_called_once_with(task.id)

def test_update_task_not_found(task_service_with_mock_repo, mock_task_repository):
    task_id = uuid4()
    user_id = uuid4()

    updated_task = TaskUpdate(title="Updated Title", description="Updated Description", due_date="2026-10-01")

    mock_task_repository.get_task_by_id.return_value = None

    with pytest.raises(task_service.TaskNotFoundError):
            task_service_with_mock_repo.update_task(user_id, task_id, updated_task)

    mock_task_repository.get_task_by_id.assert_called_once_with(task_id)


def test_update_task_forbidden(sample_task, mock_task_repository, task_service_with_mock_repo):
    user_id = uuid4()
    other_user_id = uuid4()
    task = Task(
        id = uuid4(),
        title=sample_task["title"],
        description=sample_task["description"],
        due_date=sample_task["due_date"],
        user_id=user_id
    )

    mock_task_repository.get_task_by_id.return_value = task

    updated_task = TaskUpdate(title="Updated Title", description="Updated Description", due_date="2026-10-01")
    with pytest.raises(TaskForbiddenError):
        task_service_with_mock_repo.update_task(other_user_id, task.id, updated_task)

    mock_task_repository.get_task_by_id.assert_called_once_with(task.id)
    mock_task_repository.update_task.assert_not_called()
    assert task.title == sample_task["title"]
    assert task.description == sample_task["description"]

def test_update_task_invalid_title(sample_task, mock_task_repository, task_service_with_mock_repo):
    user_id = uuid4()
    task = Task(
        id = uuid4(),
        title=sample_task["title"],
        description=sample_task["description"],
        due_date=sample_task["due_date"],
        user_id=user_id
    )

    mock_task_repository.get_task_by_id.return_value = task

    updated_task = TaskUpdate(title="   ", description="Updated Description", due_date="2026-10-01")
    with pytest.raises(task_service.InvalidTaskError):
        task_service_with_mock_repo.update_task(user_id, task.id, updated_task)

    mock_task_repository.get_task_by_id.assert_called_once_with(task.id)
    mock_task_repository.update_task.assert_not_called()
    assert task.title == sample_task["title"]
    assert task.description == sample_task["description"]
    assert task.due_date == sample_task["due_date"]

def test_update_task_success(sample_task, mock_task_repository, task_service_with_mock_repo):
    user_id = uuid4()
    task = Task(
        id=uuid4(),
        title=sample_task["title"],
        description=sample_task["description"],
        due_date=sample_task["due_date"],
        user_id=user_id
    )

    mock_task_repository.get_task_by_id.return_value = task
    mock_task_repository.update_task.return_value = task

    updated_task = TaskUpdate(title="Updated Title", description="Updated Description", due_date="2026-10-01")
    result = task_service_with_mock_repo.update_task(user_id, task.id, updated_task)

    mock_task_repository.get_task_by_id.assert_called_once_with(task.id)
    mock_task_repository.update_task.assert_called_once_with(task)
    assert result.title == updated_task.title
    assert result.description == updated_task.description

def test_update_task_preserves_unset_fields(sample_task, mock_task_repository, task_service_with_mock_repo):
    user_id = uuid4()
    task = Task(
        id = uuid4(),
        title=sample_task["title"],
        description=sample_task["description"],
        due_date=sample_task["due_date"],
        user_id=user_id
    )
    mock_task_repository.get_task_by_id.return_value = task
    mock_task_repository.update_task.return_value = task

    updated_task = TaskUpdate(title="Updated Title")
    result = task_service_with_mock_repo.update_task(user_id, task.id, updated_task)

    assert result.title == updated_task.title
    assert result.description == sample_task["description"]
    assert result.due_date == sample_task["due_date"]
    mock_task_repository.get_task_by_id.assert_called_once_with(task.id)
    mock_task_repository.update_task.assert_called_once_with(task)
       
@pytest.mark.parametrize(
    "initial_status, new_status, expected_completed_at",
    [
        ("not_started", "not_started", None),
        ("not_started", "in_progress", None),
        ("not_started", "done", "set"),
        ("in_progress", "done", "set"),
        ("done", "in_progress", None),
        ("done", "not_started", None),
        ("done", "done", "set"),
    ]
)
def test_update_task_status_transitions(initial_status, new_status, expected_completed_at, sample_task, mock_task_repository, task_service_with_mock_repo):
    user_id = uuid4()
    task = Task(
        id=uuid4(),
        title=sample_task["title"],
        description=sample_task["description"],
        due_date=sample_task["due_date"],
        user_id=user_id,
        status=initial_status
    )
    if initial_status == "done":
        task.completed_at = datetime(
            2026, 1, 1, tzinfo=timezone.utc
        )

    mock_task_repository.get_task_by_id.return_value = task
    mock_task_repository.update_task.return_value = task
    
    updated_task = TaskUpdate(status=new_status)
    result = task_service_with_mock_repo.update_task(user_id, task.id, updated_task)

    assert result.status == new_status
    if expected_completed_at == "set":
        assert result.completed_at is not None
    else:
        assert result.completed_at is None

    mock_task_repository.get_task_by_id.assert_called_once_with(task.id)
    mock_task_repository.update_task.assert_called_once_with(task)
    


def test_task_update_invalid_field_keeps_task_unchanged(mock_task_repository, task_service_with_mock_repo, sample_task):
    user_id = uuid4()
    task = Task(
        id=uuid4(),
        title=sample_task["title"],
        description=sample_task["description"],
        due_date=sample_task["due_date"],
        user_id=user_id
    )

    mock_task_repository.get_task_by_id.return_value = task

    updated_task = TaskUpdate(description="Updated Description", status=None)
    with pytest.raises(task_service.InvalidTaskError):
        task_service_with_mock_repo.update_task(user_id, task.id, updated_task)


    assert task.title == sample_task["title"]
    assert task.description == sample_task["description"]
    assert task.due_date == sample_task["due_date"]
    mock_task_repository.get_task_by_id.assert_called_once_with(task.id)
    mock_task_repository.update_task.assert_not_called()


def test_delete_task_success(sample_task, mock_task_repository, task_service_with_mock_repo):
    user_id = uuid4()
    task = Task(
        id=uuid4(),
        title=sample_task["title"],
        description=sample_task["description"],
        due_date=sample_task["due_date"],
        user_id=user_id
    )
    mock_task_repository.get_task_by_id.return_value = task
    task_service_with_mock_repo.delete_task(user_id, task.id)

    mock_task_repository.get_task_by_id.assert_called_once_with(task.id)
    mock_task_repository.delete_task.assert_called_once_with(task)
    

def test_delete_task_not_found(mock_task_repository, task_service_with_mock_repo):
    task_id = uuid4()
    user_id = uuid4()

    mock_task_repository.get_task_by_id.return_value = None

    with pytest.raises(task_service.TaskNotFoundError):
        task_service_with_mock_repo.delete_task(user_id, task_id)
    
    mock_task_repository.get_task_by_id.assert_called_once_with(task_id)
    mock_task_repository.delete_task.assert_not_called()

def test_delete_task_forbidden(sample_task, mock_task_repository, task_service_with_mock_repo):
    user_id = uuid4()
    other_user_id = uuid4()
    task = Task(
        id=uuid4(),
        title=sample_task["title"],
        description=sample_task["description"],
        due_date=sample_task["due_date"],
        user_id=user_id
    )

    mock_task_repository.get_task_by_id.return_value = task

    with pytest.raises(task_service.TaskForbiddenError):
        task_service_with_mock_repo.delete_task(other_user_id, task.id)

    mock_task_repository.get_task_by_id.assert_called_once_with(task.id)
    mock_task_repository.delete_task.assert_not_called()