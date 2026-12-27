import re

from sqlalchemy.orm import Session

from app.dao import user_dao
from app.core.security import verify_password, hash_password, create_access_token
from app.core.constants import Role
from app.utils.exceptions import BizException, ErrorCode
from app.utils.log_util import write_operation_log


def login(db: Session, username: str, password: str) -> dict:
    username = (username or "").strip()  # 容忍复制粘贴产生的首尾空格
    user = user_dao.get_by_username(db, username)
    if not user:
        raise BizException(ErrorCode.USER_NOT_FOUND, "用户不存在")
    if not verify_password(password, user.password_hash):
        raise BizException(ErrorCode.PASSWORD_ERROR, "密码错误，请重新输入")
    token = create_access_token(user.username, user.role)
    write_operation_log(db, action="login", target="用户登录", username=username)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": user.id, "username": user.username, "role": user.role},
    }


def register(db: Session, username: str, password: str, confirm_password: str) -> dict:
    username = (username or "").strip()
    if not (3 <= len(username) <= 20):
        raise BizException(ErrorCode.BAD_REQUEST, "用户名长度需为 3-20 个字符")
    if not re.fullmatch(r"[A-Za-z0-9_]+", username):
        raise BizException(ErrorCode.BAD_REQUEST, "用户名只能包含字母、数字和下划线")
    if len(password or "") < 6:
        raise BizException(ErrorCode.BAD_REQUEST, "密码长度不能少于 6 位")
    if len(password) > 32:
        raise BizException(ErrorCode.BAD_REQUEST, "密码长度不能超过 32 位")
    if password != confirm_password:
        raise BizException(ErrorCode.BAD_REQUEST, "两次输入的密码不一致")
    if user_dao.get_by_username(db, username):
        raise BizException(ErrorCode.USERNAME_EXISTS, f"用户名【{username}】已被注册，请更换")

    user = user_dao.create(db, username, hash_password(password), Role.USER)
    token = create_access_token(user.username, user.role)
    write_operation_log(db, action="register", target=f"新用户注册:{user.username}", username=username)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": user.id, "username": user.username, "role": user.role},
    }
