"""FastAPI 应用入口：聚合路由、CORS、全局异常处理。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.utils.exceptions import register_exception_handlers
from app.utils.response import success_response
from app.api import auth, goods, cart, order, warehouse, test as test_api

app = FastAPI(
    title=settings.APP_NAME,
    description="商品订单+仓储管理系统后端接口（自动化测试被测系统）",
    version="1.0.0",
)

# CORS：允许前端 5173 跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册全局异常处理器（统一返回格式）
register_exception_handlers(app)

# 聚合路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(goods.router, prefix="/api/goods", tags=["商品管理"])
app.include_router(cart.router, prefix="/api/cart", tags=["购物车"])
app.include_router(order.router, prefix="/api/orders", tags=["订单管理"])
app.include_router(warehouse.router, prefix="/api/warehouse", tags=["仓储管理"])
app.include_router(test_api.router, prefix="/api/test", tags=["测试专用"])


@app.get("/", summary="健康检查", tags=["系统"])
def root():
    return success_response({
        "service": settings.APP_NAME,
        "docs": "/docs",
        "test_logs": "/api/test/get-operation-logs",
    })
