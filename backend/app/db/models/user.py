from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Table,
)
from sqlalchemy.orm import relationship

from app.db.base import Base


sys_user_role = Table(
    "sys_user_role",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("sys_user.id"), primary_key=True),
    Column("role_id", Integer, ForeignKey("sys_role.id"), primary_key=True),
)


sys_role_menu = Table(
    "sys_role_menu",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("sys_role.id"), primary_key=True),
    Column("menu_id", Integer, ForeignKey("sys_menu.id"), primary_key=True),
)


sys_user_scope_dept = Table(
    "sys_user_scope_dept",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("sys_user.id"), primary_key=True),
    Column("dept_id", Integer, ForeignKey("sys_dept.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "sys_user"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    nickname = Column(String(50), nullable=True)
    email = Column(String(100), nullable=True)
    avatar_url = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    dept_id = Column(Integer, ForeignKey("sys_dept.id"), nullable=True)
    data_scope = Column(String(10), nullable=True, default="role")  # role|1|2|3|4|5
    creator_id = Column(Integer, ForeignKey("sys_user.id"), nullable=True)
    is_super = Column(Boolean, default=False)
    status = Column(String(1), default="0")  # 0-正常 1-停用
    create_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    dept = relationship("Dept")
    roles = relationship(
        "Role",
        secondary="sys_user_role",
        back_populates="users",
    )
    scope_depts = relationship(
        "Dept",
        secondary="sys_user_scope_dept",
        backref="scoped_users",
    )

