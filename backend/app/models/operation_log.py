from datetime import datetime

from sqlalchemy import String, Integer, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class OperationLog(Base):
    """业务操作日志，供自动化测试通过 /api/test/get-operation-logs 校验后端行为。"""
    __tablename__ = "operation_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True, comment="操作人")
    action: Mapped[str] = mapped_column(String(50), nullable=False, index=True, comment="动作，如 create_goods")
    target: Mapped[str] = mapped_column(String(100), nullable=False, comment="操作对象描述")
    detail: Mapped[str | None] = mapped_column(Text, nullable=True, comment="详情")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
