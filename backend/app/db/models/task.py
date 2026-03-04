from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    DateTime,
)
from sqlalchemy.orm import relationship

from app.db.base import Base


class Task(Base):
    __tablename__ = "sys_task"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("sys_project.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    creator_id = Column(Integer, ForeignKey("sys_user.id"), nullable=False)
    assignee_id = Column(Integer, ForeignKey("sys_user.id"), nullable=True)
    status = Column(String(20), default="todo")  # todo, in-progress, done
    priority = Column(String(10), default="normal")
    due_date = Column(DateTime, nullable=True)
    create_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    update_time = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    project = relationship("Project", back_populates="tasks")
    creator = relationship("User", foreign_keys=[creator_id])
    assignee = relationship("User", foreign_keys=[assignee_id])
    comments = relationship("Comment", back_populates="task")
