"""数据库初始化：创建全部表（幂等，可重复执行）。

PyCharm 直接运行此文件即可建表。也可使用 Alembic：
    alembic upgrade head
"""
from app.db.base import Base
from app.db.session import engine
import app.models  # noqa: F401  确保模型被注册到 metadata


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    print("[init_db] 数据库表初始化完成 ->", engine.url.database)


if __name__ == "__main__":
    init_db()
