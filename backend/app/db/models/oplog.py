from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.db.base import Base


class OperationLog(Base):
    __tablename__ = "sys_operation_log"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("sys_user.id"), nullable=True)
    path = Column(String(255), nullable=False)
    method = Column(String(10), nullable=False)
    status_code = Column(Integer, nullable=False)
    detail = Column(Text, nullable=True)
    scope_type = Column(String(20), default="dept")  # dept|project
    dept_id = Column(Integer, ForeignKey("sys_dept.id"), nullable=True)
    project_id = Column(Integer, ForeignKey("sys_project.id"), nullable=True)
    create_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    user = relationship("User")
    dept = relationship("Dept")
    project = relationship("Project")
