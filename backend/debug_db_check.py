from app.db.session import SessionLocal
from app.db.models.user import User
from app.core.security import verify_password

def main():
    db = SessionLocal()
    try:
        u = db.query(User).filter(User.username=='admin').first()
        if not u:
            print('NO ADMIN')
        else:
            print('ADMIN', u.username, 'status', u.status, 'is_super', u.is_super)
            print('pwd_hash_len', len(u.password_hash or ''))
            print('verify ok', verify_password('admin123', u.password_hash))
    finally:
        db.close()

if __name__ == '__main__':
    main()
