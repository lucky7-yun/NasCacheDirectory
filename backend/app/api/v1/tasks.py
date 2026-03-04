from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, apply_data_scope, has_permission
from app.db.session import get_db
from app.db.models.task import Task
from app.db.models.project import Project
from app.db.models.user import User
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate

router = APIRouter()


@router.get("/", response_model=List[TaskOut])
def list_tasks(project_id: int | None = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Task)
    if project_id:
        q = q.filter(Task.project_id == project_id)
    q = apply_data_scope(q, Task, current_user)
    tasks = q.all()
    return tasks


@router.post("/", response_model=TaskOut)
def create_task(data: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.get(Project, data.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    # 只有项目成员或超管或具备 task:manage 权限可以在项目内创建任务
    if not (current_user.is_super or any(m.id == current_user.id for m in project.members) or has_permission(current_user, "task:manage")):
        raise HTTPException(status_code=403, detail="Permission denied")

    task = Task(
        project_id=data.project_id,
        title=data.title,
        description=data.description,
        creator_id=current_user.id,
        assignee_id=data.assignee_id,
        status=data.status,
        priority=data.priority,
        due_date=data.due_date,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.put("/{task_id}", response_model=TaskOut)
def update_task(task_id: int, data: TaskUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    # 仅创建者、受让人、具备 task:manage 权限或超管可修改
    if not (current_user.is_super or task.creator_id == current_user.id or (task.assignee_id and task.assignee_id == current_user.id) or has_permission(current_user, "task:manage")):
        raise HTTPException(status_code=403, detail="Permission denied")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not (current_user.is_super or task.creator_id == current_user.id or has_permission(current_user, "task:manage")):
        raise HTTPException(status_code=403, detail="Permission denied")
    db.delete(task)
    db.commit()
    return {"success": True}
