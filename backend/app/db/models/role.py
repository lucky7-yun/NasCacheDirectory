from sqlalchemy import Column, Integer, String, Table, ForeignKey
from sqlalchemy.orm import relationship

from app.db.base import Base


sys_role_dept = Table(
    "sys_role_dept",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("sys_role.id"), primary_key=True),
    Column("dept_id", Integer, ForeignKey("sys_dept.id"), primary_key=True),
)


class Role(Base):
    __tablename__ = "sys_role"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    data_scope = Column(String(2), default="1")  # 1-全部数据
    status = Column(String(1), default="0")      # 0-正常 1-停用

    users = relationship(
        "User",
        secondary="sys_user_role",
        back_populates="roles",
    )

    menus = relationship(
        "Menu",
        secondary="sys_role_menu",
        back_populates="roles",
    )

    depts = relationship(
        "Dept",
        secondary="sys_role_dept",
        backref="roles",
    )

