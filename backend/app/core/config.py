from pathlib import Path
from pydantic_settings import BaseSettings

# backend/ 根目录（config.py 位于 backend/app/core/）
BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    APP_NAME: str = "商品订单管理系统"
    SECRET_KEY: str = "oms-secret-key-for-testing-2024-please-change"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 天

    # SQLite 数据库文件位于 backend/oms.db
    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'oms.db'}"

    # 允许的前端来源（CORS）
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
