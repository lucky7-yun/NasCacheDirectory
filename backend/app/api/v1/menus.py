from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.db.models.menu import Menu
from app.db.models.user import User
from app.schemas.menu import MenuOut, MenuCreate, MenuUpdate

router = APIRouter()


def build_tree(menus: list[Menu]) -> list[MenuOut]:
    id_map: dict[int, MenuOut] = {}
    roots: list[MenuOut] = []

    for m in menus:
        id_map[m.id] = MenuOut.from_orm(m)

    for m in menus:
        node = id_map[m.id]
        if m.parent_id and m.parent_id in id_map:
            parent = id_map[m.parent_id]
            parent.children.append(node)
        else:
            roots.append(node)
    return roots


@router.get("/", response_model=List[MenuOut])
def list_menus(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    menus = db.query(Menu).order_by(Menu.order_num).all()
    return menus


@router.get("/tree", response_model=List[MenuOut])
def menu_tree(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    menus = db.query(Menu).order_by(Menu.order_num).all()
    return build_tree(menus)


@router.post("/", response_model=MenuOut)
def create_menu(
    data: MenuCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")
    menu = Menu(**data.model_dump())
    db.add(menu)
    db.commit()
    db.refresh(menu)
    return menu


@router.put("/{menu_id}", response_model=MenuOut)
def update_menu(
    menu_id: int,
    data: MenuUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")
    menu = db.get(Menu, menu_id)
    if not menu:
        raise HTTPException(status_code=404, detail="Menu not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(menu, field, value)
    db.commit()
    db.refresh(menu)
    return menu


@router.delete("/{menu_id}")
def delete_menu(
    menu_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_super:
        raise HTTPException(status_code=403, detail="Permission denied")
    menu = db.get(Menu, menu_id)
    if not menu:
        return {"success": True}
    db.delete(menu)
    db.commit()
    return {"success": True}

