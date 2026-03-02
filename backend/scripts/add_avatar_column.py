from app.db.session import engine
import sqlalchemy

with engine.begin() as conn:
    try:
        conn.execute(sqlalchemy.text("ALTER TABLE sys_user ADD COLUMN avatar_url VARCHAR(255) NULL"))
        print('ALTER OK')
    except Exception as e:
        print('ALTER ERR', e)
