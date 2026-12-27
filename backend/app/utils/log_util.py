"""操作日志写入工具，供各 Service 调用，便于自动化测试校验后端行为。"""
from sqlalchemy.orm import Session

from app.models import OperationLog


def write_operation_log(
    db: Session,
    action: str,
    target: str,
    username: str | None = None,
    detail: str | None = None,
) -> None:
    log = OperationLog(username=username, action=action, target=target, detail=detail)
    db.add(log)
    db.commit()
