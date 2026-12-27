from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(..., description="用户名", examples=["admin"])
    password: str = Field(..., description="密码", examples=["admin123"])


class RegisterRequest(BaseModel):
    username: str = Field(..., description="用户名（3-20 个字符）", examples=["newuser"])
    password: str = Field(..., description="密码（不少于 6 位）", examples=["123456"])
    confirm_password: str = Field(..., description="确认密码", examples=["123456"])


class UserInfo(BaseModel):
    id: int
    username: str
    role: str

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserInfo
