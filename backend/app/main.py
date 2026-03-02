from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logging
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1 import api_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine, SessionLocal
from jose import jwt
from app.db.models.oplog import OperationLog

import queue
import threading
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(title=settings.APP_NAME)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def _startup():
        # 开发环境：尽量保证服务能起来；DB 不通时不阻塞整个应用启动
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("DB init: create_all done")
        except SQLAlchemyError:
            logger.exception("DB init failed (create_all). API may be unavailable until DB is ready.")

        # start operation log background worker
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
                    app.state.op_log_queue.put_nowait(log_item)
                except Exception:
                    logger.exception('Failed to enqueue operation log')
        except Exception:
            logger.exception('operation_logger failed')

        return response

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.on_event('shutdown')
    def _shutdown():
        try:
            q = getattr(app.state, 'op_log_queue', None)
            t = getattr(app.state, 'op_log_thread', None)
            if q is not None:
                # send sentinel and wait briefly
                try:
                    q.put_nowait(None)
                except Exception:
                    pass
            if t is not None:
                t.join(timeout=2)
        except Exception:
            logger.exception('Error during shutdown op log worker')

    return app


app = create_app()

