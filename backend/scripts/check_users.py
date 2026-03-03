from app.db.session import SessionLocal
from app.db.models.user import User
from app.core.security import get_password_hash

def ensure_users():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == 'admin').first()
        if admin:
            print('admin found:', admin.username)
        else:
            u = User(username='admin', password_hash=get_password_hash('admin123'), nickname='管理员', email='admin@example.com', is_super=True, status='0')
            db.add(u)
            db.commit()
            print('admin created')

        user1 = db.query(User).filter(User.username == 'user1').first()
        if user1:
            print('user1 found:', user1.username)
        else:
            u = User(username='user1', password_hash=get_password_hash('user123'), nickname='普通用户', email='user1@example.com', is_super=False, status='0')
            db.add(u)
            db.commit()
            print('user1 created')
    except Exception as e:
        print('error:', e)
    finally:
        db.close()

if __name__ == '__main__':
    ensure_users()
