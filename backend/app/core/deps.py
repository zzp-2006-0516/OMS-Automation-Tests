"""FastAPI 依赖：数据库会话、当前用户、角色校验。"""
from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.core.security import decode_token
from app.core.constants import Role
from app.models import User
from app.utils.exceptions import BizException, ErrorCode


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_token(authorization: str = Header(default=None)) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise BizException(ErrorCode.UNAUTHORIZED, "未登录或缺少认证令牌", 401)
    parts = authorization.split(" ", 1)
    if len(parts) != 2 or not parts[1].strip():
        raise BizException(ErrorCode.UNAUTHORIZED, "认证令牌格式错误", 401)
    return parts[1].strip()


def get_current_user(token: str = Depends(get_token), db: Session = Depends(get_db)) -> User:
    payload = decode_token(token)
    if not payload or "sub" not in payload:
        raise BizException(ErrorCode.TOKEN_INVALID, "登录已过期，请重新登录", 401)
    user = db.query(User).filter(User.username == payload["sub"]).first()
    if not user:
        raise BizException(ErrorCode.USER_NOT_FOUND, "用户不存在", 401)
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != Role.ADMIN:
        raise BizException(ErrorCode.FORBIDDEN, "无权限访问，该操作需要管理员权限", 403)
    return current_user


def require_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != Role.USER:
        raise BizException(ErrorCode.FORBIDDEN, "无权限访问，该操作需要普通用户权限", 403)
    return current_user
