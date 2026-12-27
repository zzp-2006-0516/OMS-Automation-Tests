from sqlalchemy.orm import Session, joinedload

from app.models import CartItem


def get_by_id(db: Session, cart_id: int) -> CartItem | None:
    return db.query(CartItem).filter(CartItem.id == cart_id).first()


def get_by_user_and_goods(db: Session, user_id: int, goods_id: int) -> CartItem | None:
    return (
        db.query(CartItem)
        .filter(CartItem.user_id == user_id, CartItem.goods_id == goods_id)
        .first()
    )


def list_page(db: Session, user_id: int, page: int = 1, page_size: int = 10):
    query = (
        db.query(CartItem)
        .options(joinedload(CartItem.goods))
        .filter(CartItem.user_id == user_id)
        .order_by(CartItem.id.desc())
    )
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def list_by_ids(db: Session, user_id: int, ids: list[int]) -> list[CartItem]:
    return (
        db.query(CartItem)
        .options(joinedload(CartItem.goods))
        .filter(CartItem.user_id == user_id, CartItem.id.in_(ids))
        .all()
    )


def create(db: Session, user_id: int, goods_id: int, quantity: int) -> CartItem:
    item = CartItem(user_id=user_id, goods_id=goods_id, quantity=quantity, selected=True)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete(db: Session, item: CartItem) -> None:
    db.delete(item)
    db.commit()
