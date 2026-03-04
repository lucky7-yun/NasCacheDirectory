from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship

from app.db.base import Base


class Knowledge(Base):
    __tablename__ = "sys_knowledge"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=True)
    file_path = Column(String(255), nullable=True)
    version = Column(Integer, default=1)
    creator_id = Column(Integer, ForeignKey("sys_user.id"), nullable=False)
    scope_type = Column(String(20), default="dept")  # dept|project
    dept_id = Column(Integer, ForeignKey("sys_dept.id"), nullable=True)
    project_id = Column(Integer, ForeignKey("sys_project.id"), nullable=True)
    status = Column(String(1), default="0")
    create_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    update_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    creator = relationship("User")
    dept = relationship("Dept")
    project = relationship("Project")
