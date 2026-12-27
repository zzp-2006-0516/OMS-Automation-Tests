from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.models import OperationLog
from app.utils.response import page_response

router = APIRouter()


@router.get("/get-operation-logs", summary="测试专用：获取业务操作日志",
            description="供自动化测试脚本校验后端行为，无需鉴权。可按操作人/动作筛选，分页返回。")
def get_operation_logs(
    action: str | None = Query(None, description="按动作筛选，如 create_goods"),
    username: str | None = Query(None, description="按操作人筛选"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(OperationLog)
    if action:
        query = query.filter(OperationLog.action == action)
    if username:
        query = query.filter(OperationLog.username == username)
    total = query.count()
    logs = (
        query.order_by(OperationLog.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    data = [
        {
            "id": log.id,
            "username": log.username,
            "action": log.action,
            "target": log.target,
            "detail": log.detail,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        }
        for log in logs
    ]
    return page_response(data, total, page, page_size)
