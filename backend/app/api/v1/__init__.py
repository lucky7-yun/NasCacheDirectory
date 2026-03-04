from fastapi import APIRouter

from . import auth, users, roles, menus, projects, tasks, knowledge, approvals, logs, codegen, import_export, depts

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(roles.router, prefix="/roles", tags=["roles"])
api_router.include_router(depts.router, prefix="/depts", tags=["depts"])
api_router.include_router(menus.router, prefix="/menus", tags=["menus"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
api_router.include_router(knowledge.router, prefix="/knowledge", tags=["knowledge"])
api_router.include_router(approvals.router, prefix="/approvals", tags=["approvals"])
api_router.include_router(logs.router, prefix="/logs", tags=["logs"])
api_router.include_router(codegen.router, prefix="/codegen", tags=["codegen"])
api_router.include_router(import_export.router, prefix="", tags=["import_export"])

