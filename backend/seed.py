"""种子数据初始化脚本。

PyCharm 直接运行此文件即可。会先清空旧数据再写入预置账号与丰富测试场景数据。
预置账号：
  管理员 admin / admin123
  普通用户 user1 / user123
  普通用户 user2 / user123  (额外用户，便于管理员筛选场景)
"""
import random
from datetime import datetime

from app.db.session import SessionLocal
from app.db.base import Base
from app.db.session import engine
from app.core.security import hash_password
from app.core.constants import Role, GoodsStatus, OrderStatus, WarehouseStatus, InboundStatus, OutboundStatus
from app.models import User, Goods, CartItem, Order, OrderItem, OperationLog, Warehouse, InboundOrder, OutboundOrder, Inventory


def reset_db() -> None:
    # 清空并重建表（幂等），保证种子数据干净
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def run_seed() -> None:
    reset_db()
    db = SessionLocal()
    try:
        # ---------- 用户 ----------
        admin = User(username="admin", password_hash=hash_password("admin123"), role=Role.ADMIN)
        user1 = User(username="user1", password_hash=hash_password("user123"), role=Role.USER)
        user2 = User(username="user2", password_hash=hash_password("user123"), role=Role.USER)
        db.add_all([admin, user1, user2])
        db.commit()

        # ---------- 商品（覆盖上架/下架、库存充足/告急/缺货） ----------
        goods_list = [
            Goods(name="机械键盘", category="电脑外设", image_url="https://picsum.photos/seed/kb/200",
                  price=299.0, stock=50, description="青轴机械键盘，打字舒适", status=GoodsStatus.ON),
            Goods(name="无线鼠标", category="电脑外设", image_url="https://picsum.photos/seed/mouse/200",
                  price=89.0, stock=1, description="库存告急：仅 1 件，用于边界值测试", status=GoodsStatus.ON),
            Goods(name="27寸显示器", category="显示器", image_url="https://picsum.photos/seed/mon/200",
                  price=1299.0, stock=20, description="2K 分辨率显示器", status=GoodsStatus.ON),
            Goods(name="笔记本电脑", category="电脑整机", image_url="https://picsum.photos/seed/laptop/200",
                  price=5999.0, stock=10, description="下架商品：不允许加入购物车", status=GoodsStatus.OFF),
            Goods(name="USB集线器", category="电脑外设", image_url="https://picsum.photos/seed/usb/200",
                  price=49.0, stock=0, description="缺货商品：库存为 0", status=GoodsStatus.ON),
            Goods(name="人体工学办公椅", category="办公家具", image_url="https://picsum.photos/seed/chair/200",
                  price=899.0, stock=15, description="可调节腰托办公椅", status=GoodsStatus.ON),
            Goods(name="降噪耳机", category="音频设备", image_url="https://picsum.photos/seed/headphone/200",
                  price=599.0, stock=8, description="主动降噪头戴耳机", status=GoodsStatus.ON),
            Goods(name="高清摄像头", category="电脑外设", image_url="https://picsum.photos/seed/cam/200",
                  price=199.0, stock=5, description="下架商品：不允许加入购物车", status=GoodsStatus.OFF),
            Goods(name="移动固态硬盘", category="存储设备", image_url="https://picsum.photos/seed/ssd/200",
                  price=459.0, stock=3, description="1TB 移动固态硬盘", status=GoodsStatus.ON),
            Goods(name="DDR5 内存条", category="电脑配件", image_url="https://picsum.photos/seed/ram/200",
                  price=329.0, stock=100, description="16GB DDR5 内存条", status=GoodsStatus.ON),
        ]
        db.add_all(goods_list)
        db.commit()
        goods_map = {g.name: g for g in goods_list}

        # ---------- 购物车（user1） ----------
        db.add_all([
            CartItem(user_id=user1.id, goods_id=goods_map["机械键盘"].id, quantity=2, selected=True),
            CartItem(user_id=user1.id, goods_id=goods_map["无线鼠标"].id, quantity=1, selected=True),
            CartItem(user_id=user1.id, goods_id=goods_map["27寸显示器"].id, quantity=1, selected=False),
        ])
        db.commit()

        # ---------- 订单（4 种状态） ----------
        # 为保持库存与订单一致，对 pending_paid / paid / completed 的商品扣减库存，cancelled 视为已归还
        def make_order_no():
            return "ORD" + datetime.now().strftime("%Y%m%d%H%M%S%f") + str(random.randint(100000, 999999))

        def add_order(user, status, goods_qty_pairs, commit=True):
            total = 0.0
            items = []
            for g, qty in goods_qty_pairs:
                subtotal = round(g.price * qty, 2)
                total += subtotal
                items.append(OrderItem(goods_id=g.id, goods_name=g.name, price=g.price,
                                       quantity=qty, subtotal=subtotal))
                if status in (OrderStatus.PENDING_PAID, OrderStatus.PAID, OrderStatus.COMPLETED):
                    g.stock = max(0, g.stock - qty)  # 锁定/扣减库存
            order = Order(order_no=make_order_no(), user_id=user.id,
                          total_amount=round(total, 2), status=status, items=items)
            db.add(order)
            if commit:
                db.commit()
            return order

        # 待付款（办公椅 x2，库存 15 -> 13）
        add_order(user1, OrderStatus.PENDING_PAID, [(goods_map["人体工学办公椅"], 2)])
        # 已付款（降噪耳机 x1，库存 8 -> 7）
        add_order(user1, OrderStatus.PAID, [(goods_map["降噪耳机"], 1)])
        # 已完成（移动固态硬盘 x1，库存 3 -> 2）
        add_order(user1, OrderStatus.COMPLETED, [(goods_map["移动固态硬盘"], 1)])
        # 已取消（内存条 x2，库存不扣减视为已归还，仍为 100）
        add_order(user1, OrderStatus.CANCELLED, [(goods_map["DDR5 内存条"], 2)])
        # user2 的一条待付款订单，便于管理员按用户筛选
        add_order(user2, OrderStatus.PENDING_PAID, [(goods_map["机械键盘"], 1)])

        db.commit()

        # ---------- 仓库 ----------
        wh_list = [
            Warehouse(code="WH001", name="华东主仓", location="上海市浦东新区", capacity=10000, status=WarehouseStatus.ENABLED),
            Warehouse(code="WH002", name="华北分仓", location="北京市朝阳区", capacity=5000, status=WarehouseStatus.ENABLED),
            Warehouse(code="WH003", name="华南备件仓", location="广州市天河区", capacity=2000, status=WarehouseStatus.DISABLED),
        ]
        db.add_all(wh_list)
        db.commit()
        wh_map = {w.code: w for w in wh_list}

        # ---------- 库存台账（华东主仓覆盖多种库存水平，便于边界值/预警测试） ----------
        inventory_data = [
            (goods_map["机械键盘"], wh_map["WH001"], 200, 50),      # 充足
            (goods_map["无线鼠标"], wh_map["WH001"], 5, 10),        # 预警（5<10）
            (goods_map["27寸显示器"], wh_map["WH001"], 0, 10),      # 零库存
            (goods_map["人体工学办公椅"], wh_map["WH001"], 100, 20),
            (goods_map["降噪耳机"], wh_map["WH001"], 15, 10),
            (goods_map["DDR5 内存条"], wh_map["WH001"], 300, 50),
            (goods_map["机械键盘"], wh_map["WH002"], 80, 20),
            (goods_map["移动固态硬盘"], wh_map["WH002"], 3, 10),    # 预警
        ]
        db.add_all([Inventory(goods_id=g.id, warehouse_id=w.id, quantity=q, warning_limit=lim)
                    for g, w, q, lim in inventory_data])
        db.commit()

        # ---------- 入库单（历史记录） ----------
        db.add_all([
            InboundOrder(inbound_no="IN2026120001", goods_id=goods_map["机械键盘"].id,
                         goods_name="机械键盘", warehouse_id=wh_map["WH001"].id, warehouse_name="华东主仓",
                         quantity=200, operator="admin", remark="期初入库", status=InboundStatus.CONFIRMED),
            InboundOrder(inbound_no="IN2026120002", goods_id=goods_map["DDR5 内存条"].id,
                         goods_name="DDR5 内存条", warehouse_id=wh_map["WH001"].id, warehouse_name="华东主仓",
                         quantity=300, operator="admin", remark="采购入库", status=InboundStatus.CONFIRMED),
        ])
        # ---------- 出库单（历史记录） ----------
        db.add_all([
            OutboundOrder(outbound_no="OUT2026120001", goods_id=goods_map["机械键盘"].id,
                          goods_name="机械键盘", warehouse_id=wh_map["WH001"].id, warehouse_name="华东主仓",
                          quantity=50, operator="admin", remark="销售出库", status=OutboundStatus.CONFIRMED),
        ])
        db.commit()

        # ---------- 操作日志（预置几条，便于测试日志接口） ----------
        db.add_all([
            OperationLog(username="system", action="seed", target="初始化种子数据"),
            OperationLog(username="admin", action="login", target="用户登录"),
        ])
        db.commit()

        print("[seed] 种子数据写入完成：")
        print("  用户: admin/admin123, user1/user123, user2/user123")
        print(f"  商品: {len(goods_list)} 条（含上架/下架/缺货/库存告急）")
        print("  订单状态覆盖: 待付款 / 已付款 / 已完成 / 已取消")
        print(f"  仓库: {len(wh_list)} 个，库存台账: {len(inventory_data)} 条，入库单 2 / 出库单 1")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
