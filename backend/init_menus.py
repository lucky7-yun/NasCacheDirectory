import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from app.db.session import SessionLocal
from app.db.models.menu import Menu

def init_menus():
    db = SessionLocal()
    try:
        # 检查是否已有菜单数据
        existing_menus = db.query(Menu).count()
        if existing_menus > 0:
            print("菜单数据已存在，跳过初始化")
            return

        # 创建菜单数据
        menus = [
            # 系统管理（目录）
            Menu(
                name="系统管理",
                parent_id=None,
                path="/system",
                type="M",
                icon="Setting",
                order_num=1,
                visible="0",
                status="0"
            ),
            # 用户管理（菜单）
            Menu(
                name="用户管理",
                parent_id=None,  # 稍后设置
                path="/system/user",
                component="system/user/index",
                type="C",
                icon="User",
                order_num=1,
                visible="0",
                status="0"
            ),
            # 角色管理（菜单）
            Menu(
                name="角色管理",
                parent_id=None,
                path="/system/role",
                component="system/role/index",
                type="C",
                icon="UserFilled",
                order_num=2,
                visible="0",
                status="0"
            ),
            # 菜单管理（菜单）
            Menu(
                name="菜单管理",
                parent_id=None,
                path="/system/menu",
                component="system/menu/index",
                type="C",
                icon="Menu",
                order_num=3,
                visible="0",
                status="0"
            ),
        ]

        # 先添加所有菜单
        for menu in menus:
            db.add(menu)
        db.commit()

        # 刷新以获取 ID
        db.refresh(menus[0])

        # 设置父级关系
        menus[1].parent_id = menus[0].id
        menus[2].parent_id = menus[0].id
        menus[3].parent_id = menus[0].id

        db.commit()

        print("菜单数据初始化成功！")
        print("已创建以下菜单：")
        for menu in menus:
            parent_name = "顶级" if menu.parent_id is None else menus[0].name
            print(f"  - {menu.name} (父级: {parent_name}, 类型: {menu.type})")

    except Exception as e:
        db.rollback()
        print(f"初始化菜单失败: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_menus()
