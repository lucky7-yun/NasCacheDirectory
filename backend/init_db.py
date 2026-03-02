import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from app.db.session import SessionLocal
from app.db.models.user import User
from app.core.security import get_password_hash

def init_db():
    db = SessionLocal()
    try:
        # 检查是否已存在 admin 用户
        existing_user = db.query(User).filter(User.username == "admin").first()
        if existing_user:
            print("管理员用户已存在，跳过创建")
            return

        # 创建管理员用户
        admin_user = User(
            username="admin",
            password_hash=get_password_hash("admin123"),
            nickname="管理员",
            email="admin@example.com",
            is_super=True,
            status="0"
        )
        db.add(admin_user)
        db.commit()
        print("管理员用户创建成功！")
        print("用户名: admin")
        print("密码: admin123")
    except Exception as e:
        db.rollback()
        print(f"创建用户失败: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
