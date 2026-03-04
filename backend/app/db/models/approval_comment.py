from datetime import datetime, timezone

from sqlalchemy import Column, Integer, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship

from app.db.base import Base


class ApprovalComment(Base):
    __tablename__ = "sys_approval_comment"

    id = Column(Integer, primary_key=True, index=True)
    approval_id = Column(Integer, ForeignKey("sys_approval.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("sys_user.id"), nullable=False)
    content = Column(Text, nullable=False)
    create_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    approval = relationship("Approval", back_populates="comments")
    user = relationship("User")
