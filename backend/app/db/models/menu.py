from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.db.base import Base


class Menu(Base):
    __tablename__ = "sys_menu"

    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(Integer, ForeignKey("sys_menu.id"), nullable=True)
    name = Column(String(50), nullable=False)
    path = Column(String(100), nullable=True)
    component = Column(String(100), nullable=True)
    type = Column(String(1), default="M")  # M-目录 C-菜单 F-按钮
    perms = Column(String(100), nullable=True)
    icon = Column(String(50), nullable=True)
    order_num = Column(Integer, default=0)
    visible = Column(String(1), default="0")  # 0-显示 1-隐藏
    status = Column(String(1), default="0")

    parent = relationship("Menu", remote_side=[id], backref="children")

    roles = relationship(
        "Role",
        secondary="sys_role_menu",
        back_populates="menus",
    )

