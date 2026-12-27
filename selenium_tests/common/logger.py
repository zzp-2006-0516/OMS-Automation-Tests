"""日志配置工具：全局单例 logger，同时输出到控制台与文件。"""
import logging
from logging.handlers import RotatingFileHandler
from config.config import LOG_DIR


def get_logger(name: str = "automation") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:               # 已初始化，直接复用（避免重复添加 handler）
        return logger
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(filename)s:%(lineno)d - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)

    fh = RotatingFileHandler(
        LOG_DIR / "automation.log", maxBytes=2 * 1024 * 1024,
        backupCount=3, encoding="utf-8",
    )
    fh.setLevel(logging.INFO)
    fh.setFormatter(fmt)

    logger.addHandler(ch)
    logger.addHandler(fh)
    return logger


log = get_logger()
