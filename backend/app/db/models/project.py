from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Table
from sqlalchemy.orm import relationship

from app.db.base import Base


sys_project_member = Table(
    "sys_project_member",
    Base.metadata,
    Column("project_id", Integer, ForeignKey("sys_project.id"), primary_key=True),
    Column("user_id", Integer, ForeignKey("sys_user.id"), primary_key=True),
)


class Project(Base):
    __tablename__ = "sys_project"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    creator_id = Column(Integer, ForeignKey("sys_user.id"), nullable=False)
    dept_id = Column(Integer, ForeignKey("sys_dept.id"), nullable=True)
    status = Column(String(1), default="0")  # 0-正常 1-停用
    create_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    creator = relationship("User", backref="created_projects")
    members = relationship("User", secondary="sys_project_member", backref="projects")
    tasks = relationship("Task", back_populates="project")
