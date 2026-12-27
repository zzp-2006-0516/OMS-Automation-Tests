# 商品订单管理系统 - 后端启动入口
# PyCharm 直接右键运行此文件即可启动后端服务 (http://localh8000ost:)
import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
