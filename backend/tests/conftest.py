"""pytest 公共 fixtures。

设计要点
--------
1. 在导入任何 app 模块【之前】把 DATABASE_URL 指向独立测试库，
   保证所有测试与开发数据 oms.db 完全隔离；
2. 每个测试用例函数级重建表并写入固定种子数据，测试之间互不干扰；
3. 单元测试直接拿 db 会话调用 Service；接口测试用 FastAPI TestClient
   并覆盖 get_db 依赖注入同一个会话。
"""
import os
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# 必须在 import app.* 之前设置，否则 engine 会绑定到真实 oms.db
TEST_DB_PATH = Path(__file__).resolve().parent / ".test_oms.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH}"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.db.base import Base  # noqa: E402
from app.db.session import engine, SessionLocal  # noqa: E402
from app.core.constants import Role, GoodsStatus, OrderStatus  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.models import (  # noqa: E402
    User, Goods, CartItem, Order, OrderItem, OperationLog,
)
from app.core.deps import get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.services import auth_service  # noqa: E402


# ---------------------------------------------------------------------------
# 种子数据（与 backend/seed.py 场景一致，便于复用 README 中的断言预期）
# ---------------------------------------------------------------------------
GOODS_SEED = [
    # name, category, price, stock, status
    ("机械键盘", "电脑外设", 299.0, 50, GoodsStatus.ON),
    ("无线鼠标", "电脑外设", 89.0, 1, GoodsStatus.ON),       # 库存告急，边界值测试
    ("27寸显示器", "显示器", 1299.0, 20, GoodsStatus.ON),
    ("笔记本电脑", "电脑整机", 5999.0, 10, GoodsStatus.OFF),  # 下架商品
    ("USB集线器", "电脑外设", 49.0, 0, GoodsStatus.ON),       # 缺货商品
    ("人体工学办公椅", "办公家具", 899.0, 15, GoodsStatus.ON),
    ("降噪耳机", "音频设备", 599.0, 8, GoodsStatus.ON),
    ("高清摄像头", "电脑外设", 199.0, 5, GoodsStatus.OFF),    # 下架商品
    ("移动固态硬盘", "存储设备", 459.0, 3, GoodsStatus.ON),
    ("DDR5 内存条", "电脑配件", 329.0, 100, GoodsStatus.ON),
]


def seed_db(db: Session) -> dict:
    """写入固定种子数据，返回 {'users':..., 'goods':..., 'cart_items':..., 'orders':...}。"""
    admin = User(username="admin", password_hash=hash_password("admin123"), role=Role.ADMIN)
    user1 = User(username="user1", password_hash=hash_password("user123"), role=Role.USER)
    user2 = User(username="user2", password_hash=hash_password("user123"), role=Role.USER)
    db.add_all([admin, user1, user2])
    db.commit()

    goods_list = [
        Goods(name=n, category=c, price=p, stock=s, status=st)
        for n, c, p, s, st in GOODS_SEED
    ]
    db.add_all(goods_list)
    db.commit()
    gmap = {g.name: g for g in goods_list}

    cart_items = [
        CartItem(user_id=user1.id, goods_id=gmap["机械键盘"].id, quantity=2, selected=True),
        CartItem(user_id=user1.id, goods_id=gmap["无线鼠标"].id, quantity=1, selected=True),
        CartItem(user_id=user1.id, goods_id=gmap["27寸显示器"].id, quantity=1, selected=False),
    ]
    db.add_all(cart_items)
    db.commit()

    def add_order(user, status, pairs, no, deduct=True):
        total, items = 0.0, []
        for g, qty in pairs:
            subtotal = round(g.price * qty, 2)
            total += subtotal
            items.append(OrderItem(goods_id=g.id, goods_name=g.name, price=g.price,
                                   quantity=qty, subtotal=subtotal))
            if deduct:
                g.stock = max(0, g.stock - qty)
        order = Order(order_no=no, user_id=user.id, total_amount=round(total, 2),
                      status=status, items=items)
        db.add(order)
        return order

    orders = [
        add_order(user1, OrderStatus.PENDING_PAID, [(gmap["人体工学办公椅"], 2)], "ORDTEST0001"),
        add_order(user1, OrderStatus.PAID, [(gmap["降噪耳机"], 1)], "ORDTEST0002"),
        add_order(user1, OrderStatus.COMPLETED, [(gmap["移动固态硬盘"], 1)], "ORDTEST0003"),
        add_order(user1, OrderStatus.CANCELLED, [(gmap["DDR5 内存条"], 2)], "ORDTEST0004", deduct=False),
        add_order(user2, OrderStatus.PENDING_PAID, [(gmap["机械键盘"], 1)], "ORDTEST0005"),
    ]
    db.add_all([
        OperationLog(username="system", action="seed", target="初始化种子数据"),
        OperationLog(username="admin", action="login", target="用户登录"),
    ])
    db.commit()
    return {
        "users": {"admin": admin, "user1": user1, "user2": user2},
        "goods": gmap,
        "cart_items": cart_items,
        "orders": orders,
    }


@pytest.fixture()
def db():
    """每个用例：重建表 + 固定种子数据，返回独立 Session。"""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    seed_db(session)
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def seeded(db):
    """重新读取一次种子对象映射（供需要按名称取实体的用例使用）。"""
    return {
        "admin": db.query(User).filter_by(username="admin").first(),
        "user1": db.query(User).filter_by(username="user1").first(),
        "user2": db.query(User).filter_by(username="user2").first(),
        "goods": {g.name: g for g in db.query(Goods).all()},
        "cart_items": db.query(CartItem).order_by(CartItem.id).all(),
        "orders": db.query(Order).order_by(Order.id).all(),
    }


@pytest.fixture()
def admin_headers(db):
    token = auth_service.login(db, "admin", "admin123")["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def user_headers(db):
    token = auth_service.login(db, "user1", "user123")["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def user2_headers(db):
    token = auth_service.login(db, "user2", "user123")["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def client(db):
    """FastAPI 测试客户端，绕过 HTTP 服务，共享同一个测试会话。"""
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
