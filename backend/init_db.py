import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from app.db.session import SessionLocal
from app.db.models.user import User
from app.core.security import get_password_hash
from app.db.session import engine
import sqlalchemy

def init_db():
    db = SessionLocal()
    try:
        # Ensure avatar_url column exists (MySQL)
        try:
            with engine.connect() as conn:
                conn.execute(sqlalchemy.text("ALTER TABLE sys_user ADD COLUMN IF NOT EXISTS avatar_url VARCHAR(255) NULL;"))
        except Exception:
            # best-effort: ignore if ALTER fails on older MySQL
            pass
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
            avatar_url="https://www.gravatar.com/avatar/" + __import__('hashlib').md5(b'admin@example.com').hexdigest() + "?d=identicon&s=128",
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
