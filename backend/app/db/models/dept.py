from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.db.base import Base


class Dept(Base):
    __tablename__ = "sys_dept"

    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(Integer, ForeignKey("sys_dept.id"), nullable=True)
    name = Column(String(50), nullable=False)
    order_num = Column(Integer, default=0)
    status = Column(String(1), default="0")  # 0-正常 1-停用

    parent = relationship("Dept", remote_side=[id], backref="children")

