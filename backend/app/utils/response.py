"""统一响应格式：{"code": 200, "message": "success", "data": ...}"""
from typing import Any


def success_response(data: Any = None, message: str = "success", code: int = 200) -> dict:
    return {"code": code, "message": message, "data": data}


def page_response(items: list, total: int, page: int, page_size: int) -> dict:
    return success_response({
        "list": items,
        "total": total,
        "page": page,
        "page_size": page_size,
    })
