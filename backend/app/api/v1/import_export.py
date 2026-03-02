import csv
import io
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Response
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.db.models.project import Project
from app.db.models.user import User

router = APIRouter()


@router.get("/export/projects")
def export_projects(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # only super or project members can export; for simplicity allow super only
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")

    projects = db.query(Project).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "name", "description", "creator_id", "dept_id", "status", "create_time"])
    for p in projects:
        writer.writerow([p.id, p.name, p.description or "", p.creator_id, p.dept_id or "", p.status, p.create_time])

    return Response(content=output.getvalue(), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=projects.csv"})


@router.post("/import/projects")
def import_projects(file: UploadFile = File(...), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")
    content = file.file.read().decode('utf-8')
    reader = csv.DictReader(io.StringIO(content))
    created = 0
    for row in reader:
        name = row.get('name') or row.get('名称')
        if not name:
            continue
        p = Project(name=name, description=row.get('description'), creator_id=current_user.id)
        db.add(p)
        created += 1
    db.commit()
    return {"created": created}
