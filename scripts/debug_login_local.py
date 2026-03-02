from app.db.session import SessionLocal
from app.db.models.user import User
from app.core.security import verify_password, get_password_hash

db = SessionLocal()
try:
    u = db.query(User).filter(User.username=='admin').first()
    if not u:
        print('NO ADMIN')
    else:
        print('ADMIN', u.username, 'status', u.status, 'is_super', u.is_super)
        try:
            print('pwd_hash_len', len(u.password_hash or ''))
            ok = verify_password('admin123', u.password_hash)
            print('verify ok', ok)
        except Exception as e:
            print('verify exception', e)
finally:
    db.close()
