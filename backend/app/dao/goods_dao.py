from sqlalchemy.orm import Session

from app.models import Goods


def get_by_id(db: Session, goods_id: int) -> Goods | None:
    return db.query(Goods).filter(Goods.id == goods_id).first()


def list_page(
    db: Session,
    name: str | None = None,
    category: str | None = None,
    status: str | None = None,
    page: int = 1,
    page_size: int = 10,
):
    query = db.query(Goods)
    if name:
        query = query.filter(Goods.name.like(f"%{name}%"))
    if category:
        query = query.filter(Goods.category.like(f"%{category}%"))
    if status:
        query = query.filter(Goods.status == status)
    total = query.count()
    items = (
        query.order_by(Goods.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return items, total


def create(db: Session, **kwargs) -> Goods:
    goods = Goods(**kwargs)
    db.add(goods)
    db.commit()
    db.refresh(goods)
    return goods


def update_fields(db: Session, goods: Goods, data: dict) -> Goods:
    for k, v in data.items():
        if v is not None:
            setattr(goods, k, v)
    db.commit()
    db.refresh(goods)
    return goods


def delete(db: Session, goods: Goods) -> None:
    db.delete(goods)
    db.commit()
