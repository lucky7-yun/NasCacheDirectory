import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from app.db.session import SessionLocal
from app.db.models.menu import Menu

def check_menus():
    db = SessionLocal()
    try:
        menus = db.query(Menu).order_by(Menu.order_num).all()
        print(f"数据库中菜单数量: {len(menus)}")
        for menu in menus:
            print(f"\nID: {menu.id}")
            print(f"名称: {menu.name}")
            print(f"父级ID: {menu.parent_id}")
            print(f"路径: {menu.path}")
            print(f"组件: {menu.component}")
            print(f"类型: {menu.type}")
            print(f"图标: {menu.icon}")
            print(f"排序: {menu.order_num}")
            print(f"状态: {menu.status}")
    except Exception as e:
        print(f"查询失败: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_menus()
