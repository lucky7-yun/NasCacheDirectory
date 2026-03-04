from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logging
from sqlalchemy.exc import SQLAlchemyError
from contextlib import asynccontextmanager

from app.api.v1 import api_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine, SessionLocal
from jose import jwt
from app.db.models.oplog import OperationLog
import sqlalchemy

import queue
import threading

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("DB init: create_all done")
        except SQLAlchemyError:
            logger.exception("DB init failed (create_all). API may be unavailable until DB is ready.")

        try:
            with engine.begin() as conn:
                try:
                    conn.execute(sqlalchemy.text("ALTER TABLE sys_user ADD COLUMN creator_id INT NULL"))
                except Exception:
                    conn.execute(sqlalchemy.text("SELECT creator_id FROM sys_user LIMIT 1"))
            logger.info("DB init: ensured sys_user.creator_id")
        except Exception:
            logger.exception("DB init: failed to ensure sys_user.creator_id")

        app.state.op_log_queue = queue.Queue()

        def _op_worker():
            q = app.state.op_log_queue
            while True:
                item = q.get()
                if item is None:
                    break
                try:
                    db = SessionLocal()
                    db.add(OperationLog(**item))
                    db.commit()
                    db.close()
                except Exception:
                    logger.exception('Failed to persist operation log')
                finally:
                    try:
                        q.task_done()
                    except Exception:
                        pass

        t = threading.Thread(target=_op_worker, daemon=True)
        app.state.op_log_thread = t
        t.start()

        try:
            from app.db.session import SessionLocal
            from app.db.models.user import User
            from app.core.security import get_password_hash
            db = SessionLocal()
            try:
                admin = db.query(User).filter(User.username == "admin").first()
                if not admin:
                    db.add(User(
                        username="admin",
                        password_hash=get_password_hash("admin123"),
                        nickname="管理员",
                        email="admin@example.com",
                        phone="13800000000",
                        is_super=True,
                        status="0"
                    ))
                    db.commit()
                elif not admin.phone:
                    admin.phone = "13800000000"
                    db.commit()
                user1 = db.query(User).filter(User.username == "user1").first()
                if not user1:
                    db.add(User(
                        username="user1",
                        password_hash=get_password_hash("user123"),
                        nickname="普通用户",
                        email="user1@example.com",
                        phone="13800000001",
                        is_super=False,
                        status="0"
                    ))
                    db.commit()
                elif not user1.phone:
                    user1.phone = "13800000001"
                    db.commit()
            finally:
                db.close()
        except Exception:
            logger.exception("Failed to ensure default users")

        try:
            yield
        finally:
            try:
                q = getattr(app.state, 'op_log_queue', None)
                t = getattr(app.state, 'op_log_thread', None)
                if q is not None:
                    try:
                        q.put_nowait(None)
                    except Exception:
                        pass
                if t is not None:
                    t.join(timeout=2)
            except Exception:
                logger.exception('Error during shutdown op log worker')

    app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix="/api/v1")

    # serve static files (avatars, uploads)
    app.mount("/static", StaticFiles(directory="static"), name="static")

    @app.middleware("http")
    async def operation_logger(request, call_next):
        response = await call_next(request)

        try:
            method = request.method.upper()
            path = request.url.path
            if method in ("POST", "PUT", "DELETE"):
                user_id = None
                try:
                    auth = request.headers.get('authorization')
                    if auth and auth.lower().startswith('bearer '):
                        token = auth.split(None, 1)[1]
                        try:
                            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
                            sub = payload.get('sub')
                            if sub:
                                user_id = int(sub)
                        except Exception:
                            user_id = None
                except Exception:
                    user_id = None

                log_item = {
                    'user_id': user_id,
                    'path': path,
                    'method': method,
                    'status_code': getattr(response, 'status_code', 0),
                    'detail': None,
                }
                try:
                    q = getattr(app.state, 'op_log_queue', None)
                    if q is not None:
                        q.put_nowait(log_item)
                except Exception:
                    logger.exception('Failed to enqueue operation log')
        except Exception:
            logger.exception('operation_logger failed')

        return response

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()


# Ensure default users exist at import time (helps tests which instantiate TestClient)
try:
    from app.db.session import SessionLocal
    from app.db.models.user import User
    from app.core.security import get_password_hash
    with engine.begin() as conn:
        try:
            conn.execute(sqlalchemy.text("ALTER TABLE sys_user ADD COLUMN creator_id INT NULL"))
        except Exception:
            conn.execute(sqlalchemy.text("SELECT creator_id FROM sys_user LIMIT 1"))
    db = SessionLocal()
    try:
        if db.query(User).filter(User.username == 'admin').first() is None:
            db.add(User(username='admin', password_hash=get_password_hash('admin123'), nickname='管理员', email='admin@example.com', phone='13800000000', is_super=True, status='0'))
            db.commit()
        else:
            admin = db.query(User).filter(User.username == 'admin').first()
            if admin and not admin.phone:
                admin.phone = '13800000000'
                db.commit()
        if db.query(User).filter(User.username == 'user1').first() is None:
            db.add(User(username='user1', password_hash=get_password_hash('user123'), nickname='普通用户', email='user1@example.com', phone='13800000001', is_super=False, status='0'))
            db.commit()
        else:
            user1 = db.query(User).filter(User.username == 'user1').first()
            if user1 and not user1.phone:
                user1.phone = '13800000001'
                db.commit()
    finally:
        db.close()
except Exception:
    logger.exception('Failed to ensure default users at import time')

