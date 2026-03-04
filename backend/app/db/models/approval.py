from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship

from app.db.base import Base


class Approval(Base):
    __tablename__ = "sys_approval"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    initiator_id = Column(Integer, ForeignKey("sys_user.id"), nullable=False)
    approver_id = Column(Integer, ForeignKey("sys_user.id"), nullable=True)
    status = Column(String(20), default="pending")  # pending, approved, rejected
    scope_type = Column(String(20), default="dept")  # dept|project
    dept_id = Column(Integer, ForeignKey("sys_dept.id"), nullable=True)
    project_id = Column(Integer, ForeignKey("sys_project.id"), nullable=True)
    target_type = Column(String(50), nullable=True)
    target_id = Column(Integer, nullable=True)
    create_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    update_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    initiator = relationship("User", foreign_keys=[initiator_id])
    approver = relationship("User", foreign_keys=[approver_id])
    dept = relationship("Dept")
    project = relationship("Project")
    comments = relationship("ApprovalComment", back_populates="approval")
