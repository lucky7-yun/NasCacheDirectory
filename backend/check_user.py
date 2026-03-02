from app.db.session import SessionLocal
from app.db.models.user import User

def check_users():
    db = SessionLocal()
    try:
        users = db.query(User).all()
        print(f"数据库中用户数量: {len(users)}")
        for user in users:
            print(f"\n用户ID: {user.id}")
            print(f"用户名: {user.username}")
            print(f"昵称: {user.nickname}")
            print(f"密码哈希: {user.password_hash}")
            print(f"状态: {user.status}")
            print(f"是否超级管理员: {user.is_super}")
    except Exception as e:
        print(f"查询失败: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_users()
