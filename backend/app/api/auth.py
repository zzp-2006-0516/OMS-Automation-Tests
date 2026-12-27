from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services import auth_service
from app.utils.response import success_response

router = APIRouter()


@router.post("/login", summary="用户登录", description="正确返回 token；用户不存在/密码错误返回不同中文提示。")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    return success_response(auth_service.login(db, req.username, req.password))


@router.post("/register", summary="用户注册", description="注册新普通用户，成功后直接返回 token；用户名重复/密码过短/两次密码不一致返回可区分中文提示。")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    return success_response(
        auth_service.register(db, req.username, req.password, req.confirm_password),
        "注册成功",
    )


@router.get("/me", summary="获取当前登录用户信息")
def me(current_user: User = Depends(get_current_user)):
    return success_response({
        "id": current_user.id,
        "username": current_user.username,
        "role": current_user.role,
    })
