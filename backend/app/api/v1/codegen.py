from typing import Any, Dict

from fastapi import APIRouter, Body, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.db.base import Base
from app.db.models.user import User

router = APIRouter()


class CodegenIn(BaseModel):
    model_name: str


@router.post("/generate")
def generate_code(
    payload: CodegenIn | None = Body(default=None),
    model_name: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Generate a tiny CRUD skeleton (Pydantic + FastAPI) for a given SQLAlchemy model name.

    This is a developer convenience endpoint and returns a string template.
    """
    # security: only super users
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")

    final_model_name = (payload.model_name if payload else model_name) if (payload or model_name) else None
    if not final_model_name:
        raise HTTPException(status_code=422, detail="model_name is required")

    # find model class by name
    model_cls = None
    for mapper in Base.registry.mappers:
        try:
            cls = mapper.class_
            if getattr(cls, "__name__", None) == final_model_name:
                model_cls = cls
                break
        except Exception:
            continue

    if model_cls is None:
        raise HTTPException(status_code=404, detail="Model not found")

    # introspect columns
    cols = []
    for col in getattr(model_cls, "__table__").columns:
        cols.append((col.name, str(col.type)))

    # simple template
    pydantic_fields = "\n".join([f"    {n}: str | None = None" for n, _ in cols if n != 'id'])
    template = f"""from pydantic import BaseModel\nfrom fastapi import APIRouter, Depends\nfrom sqlalchemy.orm import Session\n\nfrom app.db.session import get_db\nfrom app.db.models import {final_model_name}\n\nclass {final_model_name}Base(BaseModel):\n{pydantic_fields}\n\nrouter = APIRouter()\n\n@router.get('/')\ndef list_items(db: Session = Depends(get_db)):\n    return db.query({final_model_name}).all()\n"""

    return {"model": final_model_name, "template": template}
