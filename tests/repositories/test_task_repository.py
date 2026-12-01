from datetime import date, datetime, timezone, timedelta
from uuid import uuid4

from app.database_models import Task
from app.schemas import TaskStatus


def test_create_task_success(task_repository, db_session, test_user):
    task = Task(
        title="Test Title",
        description="Test Description",
        due_date=date(2026, 9, 30),
        user_id=test_user.id
    )

    result = task_repository.create_task(task)

    assert result.id is not None
    assert result.title == "Test Title"
    assert result.description == "Test Description"
    assert result.due_date == date(2026, 9, 30)
    assert result.user_id == test_user.id
    assert result.status == TaskStatus.NOT_STARTED
    assert result.completed_at is None
    assert result.created_at is not None

    db_session.expire_all()
    saved_task = db_session.get(Task, result.id)

    assert saved_task is not None
    assert saved_task.title == "Test Title"


def test_get_task_by_id_success(task_repository, db_session, test_user):
    task = Task(
        title="Test Title",
        description="Test Description",
        due_date=date(2026, 9, 30),
        user_id=test_user.id
    )

    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    result = task_repository.get_task_by_id(task.id)

    assert result is not None
    assert result.id == task.id
    assert result.title == task.title
    assert result.description == task.description
    assert result.due_date == task.due_date
    assert result.user_id == test_user.id


def test_get_task_by_id_not_found(task_repository):
    result = task_repository.get_task_by_id(uuid4())

    assert result is None


def test_update_task_success(task_repository, db_session, test_user):
    task = Task(
        title="Original Title",
        description="Original Description",
        due_date=date(2026, 9, 30),
        user_id=test_user.id
    )

    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    task.title = "Updated Title"
    task.description = "Updated Description"
    task.due_date = date(2026, 10, 1)
    task.status = TaskStatus.IN_PROGRESS

    result = task_repository.update_task(task)

    assert result.title == "Updated Title"
    assert result.description == "Updated Description"
    assert result.due_date == date(2026, 10, 1)
    assert result.status == TaskStatus.IN_PROGRESS

    db_session.expire_all()
    saved_task = db_session.get(Task, task.id)

    assert saved_task.title == "Updated Title"
    assert saved_task.description == "Updated Description"
    assert saved_task.due_date == date(2026, 10, 1)
    assert saved_task.status == TaskStatus.IN_PROGRESS


def test_delete_task_success(task_repository, db_session, test_user):
    task = Task(
        title="Test Title",
        user_id=test_user.id
    )

    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    task_id = task.id

    task_repository.delete_task(task)

    assert db_session.get(Task, task_id) is None


def test_get_tasks_by_user_id_only_returns_users_tasks(
    task_repository, db_session, test_user, second_user
):
    task1 = Task(
        title="First User Task",
        user_id=test_user.id
    )

    task2 = Task(
        title="Second User Task",
        user_id=second_user.id
    )

    db_session.add_all([task1, task2])
    db_session.commit()

    result = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=None,
        due_before=None,
        due_after=None,
        limit=20,
        offset=0
    )

    assert len(result) == 1

    task, user_email = result[0]

    assert task.id == task1.id
    assert user_email == test_user.email


def test_get_tasks_by_user_id_no_tasks(task_repository, test_user):
    result = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=None,
        due_before=None,
        due_after=None,
        limit=20,
        offset=0
    )

    assert result == []


def test_get_tasks_by_user_id_filters_by_status(
    task_repository, db_session, test_user
):
    task1 = Task(
        title="Not Started Task",
        user_id=test_user.id,
        status=TaskStatus.NOT_STARTED
    )

    task2 = Task(
        title="In Progress Task",
        user_id=test_user.id,
        status=TaskStatus.IN_PROGRESS
    )

    db_session.add_all([task1, task2])
    db_session.commit()

    result = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=TaskStatus.NOT_STARTED,
        due_before=None,
        due_after=None,
        limit=20,
        offset=0
    )

    assert len(result) == 1

    task, user_email = result[0]

    assert task.id == task1.id
    assert user_email == test_user.email


def test_get_tasks_by_user_id_filters_by_due_date(
    task_repository, db_session, test_user
):
    task1 = Task(
        title="Task 1",
        due_date=date(2026, 9, 30),
        user_id=test_user.id
    )

    task2 = Task(
        title="Task 2",
        due_date=date(2026, 10, 15),
        user_id=test_user.id
    )

    db_session.add_all([task1, task2])
    db_session.commit()

    # Excludes later tasks
    result = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=None,
        due_before=date(2026, 10, 1),
        due_after=None,
        limit=20,
        offset=0
    )

    assert {task.id for task, _ in result} == {task1.id}

    # Includes tasks on the upper boundary
    result = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=None,
        due_before=date(2026, 10, 15),
        due_after=None,
        limit=20,
        offset=0
    )

    assert {task.id for task, _ in result} == {
        task1.id, task2.id
    }

    # Excludes earlier tasks
    result = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=None,
        due_before=None,
        due_after=date(2026, 10, 1),
        limit=20,
        offset=0
    )

    assert {task.id for task, _ in result} == {task2.id}

    # Includes tasks on the lower boundary
    result = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=None,
        due_before=None,
        due_after=date(2026, 9, 30),
        limit=20,
        offset=0
    )

    assert {task.id for task, _ in result} == {
        task1.id, task2.id
    }


def test_get_tasks_by_user_id_combined_filters(
    task_repository, db_session, test_user
):
    task1 = Task(
        title="Matching Task",
        user_id=test_user.id,
        status=TaskStatus.NOT_STARTED,
        due_date=date(2026, 10, 5)
    )

    task2 = Task(
        title="Wrong Status",
        user_id=test_user.id,
        status=TaskStatus.IN_PROGRESS,
        due_date=date(2026, 10, 5)
    )

    task3 = Task(
        title="Outside Date Range",
        user_id=test_user.id,
        status=TaskStatus.NOT_STARTED,
        due_date=date(2026, 10, 20)
    )

    task4 = Task(
        title="Before Date Range",
        user_id=test_user.id,
        status=TaskStatus.NOT_STARTED,
        due_date=date(2026, 9, 20)
    )

    db_session.add_all([task1, task2, task3, task4])
    db_session.commit()

    result = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=TaskStatus.NOT_STARTED,
        due_before=date(2026, 10, 10),
        due_after=date(2026, 10, 1),
        limit=20,
        offset=0
    )

    assert len(result) == 1
    assert result[0][0].id == task1.id


def test_get_tasks_by_user_id_ordering(
    task_repository, db_session, test_user
):
    base_time = datetime(2026, 11, 1, tzinfo=timezone.utc)

    tasks = [
        Task(
            title=f"Task {i}",
            user_id=test_user.id,
            created_at=base_time + timedelta(days=i)
        )
        for i in range(3)
    ]

    db_session.add_all(tasks)
    db_session.commit()

    result = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=None,
        due_before=None,
        due_after=None,
        limit=20,
        offset=0
    )

    returned_ids = [task.id for task, _ in result]

    assert returned_ids == [
        tasks[2].id,
        tasks[1].id,
        tasks[0].id
    ]


def test_get_tasks_by_user_id_pagination(
    task_repository, db_session, test_user
):
    same_time = datetime(2026, 11, 1, tzinfo=timezone.utc)

    tasks = [
        Task(
            title=f"Task {i}",
            user_id=test_user.id,
            created_at=same_time
        )
        for i in range(5)
    ]

    db_session.add_all(tasks)
    db_session.commit()

    expected_ids = sorted(
        [task.id for task in tasks],
        reverse=True
    )

    first_page = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=None,
        due_before=None,
        due_after=None,
        limit=2,
        offset=0
    )

    second_page = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=None,
        due_before=None,
        due_after=None,
        limit=2,
        offset=2
    )

    third_page = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=None,
        due_before=None,
        due_after=None,
        limit=2,
        offset=4
    )

    assert [task.id for task, _ in first_page] == expected_ids[:2]
    assert [task.id for task, _ in second_page] == expected_ids[2:4]
    assert [task.id for task, _ in third_page] == expected_ids[4:]

    all_returned_ids = [
        task.id
        for page in (first_page, second_page, third_page)
        for task, _ in page
    ]

    assert len(all_returned_ids) == len(set(all_returned_ids)) == 5


def test_get_tasks_by_user_id_offset_exceeds_total(
    task_repository, db_session, test_user
):
    task = Task(
        title="Test Task",
        user_id=test_user.id
    )

    db_session.add(task)
    db_session.commit()

    result = task_repository.get_tasks_by_user_id(
        user_id=test_user.id,
        status=None,
        due_before=None,
        due_after=None,
        limit=20,
        offset=10
    )

    assert result == []