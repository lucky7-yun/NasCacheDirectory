from typing import List
import hashlib

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, apply_data_scope, has_permission
from app.db.session import get_db
from app.db.models.project import Project
from app.db.models.user import User
from app.schemas.project import ProjectCreate, ProjectOut, ProjectUpdate, ProjectMemberOut

router = APIRouter()


def _member_profile(u: User) -> ProjectMemberOut:
    avatar = u.avatar_url
    if not avatar and u.email:
        m = hashlib.md5(u.email.strip().lower().encode())
        avatar = f"https://www.gravatar.com/avatar/{m.hexdigest()}?d=identicon&s=64"
    return ProjectMemberOut(
        id=u.id,
        username=u.username,
        nickname=u.nickname,
        email=u.email,
        avatar_url=avatar,
    )


@router.get("/", response_model=List[ProjectOut])
def list_projects(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Project)
    if current_user.is_super:
        q = apply_data_scope(q, Project, current_user)
    else:
        q = q.join(Project.members).filter(User.id == current_user.id)
    projects = q.all()
    result = []
    for p in projects:
        member_ids = [m.id for m in p.members]
        result.append(
            ProjectOut(
                id=p.id,
                name=p.name,
                description=p.description,
                dept_id=p.dept_id,
                status=p.status,
                creator_id=p.creator_id,
                create_time=p.create_time,
                member_ids=member_ids,
                member_users=[_member_profile(m) for m in p.members],
            )
        )
    return result


@router.post("/", response_model=ProjectOut)
def create_project(data: ProjectCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = Project(
        name=data.name,
        description=data.description,
        creator_id=current_user.id,
        dept_id=data.dept_id,
        status=data.status,
    )
    # permission: project creation allowed if user is super, has project manage perm, or will be member
    if not (current_user.is_super or has_permission(current_user, "project:manage")):
        # allow creating project only if current user will be a member
        member_ids = data.member_ids or []
        if current_user.id not in member_ids:
            raise HTTPException(status_code=403, detail="Permission denied")

    db.add(project)
    # add members
    if data.member_ids:
        users = db.query(User).filter(User.id.in_(data.member_ids)).all()
        project.members = users

    db.commit()
    db.refresh(project)

    return ProjectOut(
        id=project.id,
        name=project.name,
        description=project.description,
        dept_id=project.dept_id,
        status=project.status,
        creator_id=project.creator_id,
        create_time=project.create_time,
        member_ids=[m.id for m in project.members],
        member_users=[_member_profile(m) for m in project.members],
    )


@router.put("/{project_id}", response_model=ProjectOut)
def update_project(project_id: int, data: ProjectUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    # allow if super, creator, or has project manage permission
    if not (current_user.is_super or project.creator_id == current_user.id or has_permission(current_user, "project:manage")):
        raise HTTPException(status_code=403, detail="Permission denied")

    for field, value in data.model_dump(exclude_unset=True).items():
        if field == "member_ids":
            users = db.query(User).filter(User.id.in_(value)).all() if value is not None else []
            project.members = users
        else:
            setattr(project, field, value)

    db.commit()
    db.refresh(project)

    return ProjectOut(
        id=project.id,
        name=project.name,
        description=project.description,
        dept_id=project.dept_id,
        status=project.status,
        creator_id=project.creator_id,
        create_time=project.create_time,
        member_ids=[m.id for m in project.members],
        member_users=[_member_profile(m) for m in project.members],
    )


@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if not (current_user.is_super or project.creator_id == current_user.id or has_permission(current_user, "project:manage")):
        raise HTTPException(status_code=403, detail="Permission denied")
    db.delete(project)
    db.commit()
    return {"success": True}
