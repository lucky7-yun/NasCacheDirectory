from datetime import datetime, timezone

from sqlalchemy import Column, Integer, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship

from app.db.base import Base


class Comment(Base):
    __tablename__ = "sys_comment"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("sys_task.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("sys_user.id"), nullable=False)
    content = Column(Text, nullable=False)
    create_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    task = relationship("Task", back_populates="comments")
    user = relationship("User")
