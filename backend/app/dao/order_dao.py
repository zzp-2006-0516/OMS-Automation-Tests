from sqlalchemy.orm import Session, joinedload

from app.models import Order, User


def get_by_id(db: Session, order_id: int) -> Order | None:
    return (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.user))
        .filter(Order.id == order_id)
        .first()
    )


def get_by_order_no(db: Session, order_no: str) -> Order | None:
    return db.query(Order).filter(Order.order_no == order_no).first()


def list_user_orders(
    db: Session, user_id: int, status: str | None = None, page: int = 1, page_size: int = 10
):
    query = db.query(Order).options(joinedload(Order.items)).filter(Order.user_id == user_id)
    if status:
        query = query.filter(Order.status == status)
    total = query.count()
    items = query.order_by(Order.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def list_all_orders(
    db: Session,
    order_no: str | None = None,
    status: str | None = None,
    username: str | None = None,
    page: int = 1,
    page_size: int = 10,
):
    query = db.query(Order).options(joinedload(Order.items), joinedload(Order.user))
    if order_no:
        query = query.filter(Order.order_no.like(f"%{order_no}%"))
    if status:
        query = query.filter(Order.status == status)
    if username:
        query = query.join(User).filter(User.username.like(f"%{username}%"))
    total = query.count()
    items = query.order_by(Order.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total
