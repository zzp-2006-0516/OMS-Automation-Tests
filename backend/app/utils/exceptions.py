"""业务异常与全局异常处理，保证所有接口返回统一格式且 message 清晰中文。"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class ErrorCode:
    SUCCESS = 200
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    SERVER_ERROR = 500
    VALIDATION_ERROR = 422

    # 认证
    USER_NOT_FOUND = 4001
    PASSWORD_ERROR = 4002
    TOKEN_INVALID = 4003
    USERNAME_EXISTS = 4004

    # 商品
    GOODS_NOT_FOUND = 4101
    GOODS_OFF_SHELF = 4102
    GOODS_STOCK_NEGATIVE = 4103
    GOODS_PRICE_NEGATIVE = 4104
    GOODS_REFERENCED_BY_CART = 4105
    GOODS_REFERENCED_BY_ORDER = 4106

    # 购物车
    CART_ITEM_NOT_FOUND = 4201
    CART_GOODS_OFF_SHELF = 4202
    CART_QTY_OVER_STOCK = 4203
    CART_QTY_INVALID = 4204
    CART_GOODS_NOT_EXIST = 4205

    # 订单
    ORDER_NOT_FOUND = 4301
    ORDER_NO_SELECTED = 4302
    ORDER_STOCK_INSUFFICIENT = 4303
    ORDER_CANNOT_CANCEL = 4304
    ORDER_CANNOT_COMPLETE = 4305
    ORDER_FORBIDDEN = 4306

    # 仓储 - 仓位/仓库
    WAREHOUSE_NOT_FOUND = 4401
    WAREHOUSE_CODE_EXISTS = 4402
    WAREHOUSE_DISABLED = 4403
    WAREHOUSE_HAS_STOCK = 4404
    # 仓储 - 入库
    INBOUND_NOT_FOUND = 4411
    INBOUND_CONFIRMED = 4412
    INBOUND_QTY_INVALID = 4413
    # 仓储 - 出库
    OUTBOUND_NOT_FOUND = 4421
    OUTBOUND_CONFIRMED = 4422
    OUTBOUND_QTY_INVALID = 4423
    OUTBOUND_STOCK_INSUFFICIENT = 4424
    # 仓储 - 库存
    INVENTORY_NOT_FOUND = 4431


class BizException(Exception):
    """业务异常：携带业务 code、中文 message 与 HTTP 状态码。"""

    def __init__(self, code: int, message: str, http_status: int = 200):
        self.code = code
        self.message = message
        self.http_status = http_status
        super().__init__(message)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(BizException)
    async def biz_exception_handler(request: Request, exc: BizException):
        return JSONResponse(
            status_code=exc.http_status,
            content={"code": exc.code, "message": exc.message, "data": None},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        # 提取首个校验错误的中文友好提示，便于边界值测试断言
        msg = "参数校验失败"
        if exc.errors():
            err = exc.errors()[0]
            loc = ".".join(str(x) for x in err.get("loc", []) if x != "body")
            tip = err.get("msg", "")
            msg = f"参数校验失败：{loc} {tip}".strip()
        return JSONResponse(
            status_code=200,
            content={"code": ErrorCode.VALIDATION_ERROR, "message": msg, "data": None},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=200,
            content={
                "code": ErrorCode.SERVER_ERROR,
                "message": f"服务器内部错误：{exc}",
                "data": None,
            },
        )
