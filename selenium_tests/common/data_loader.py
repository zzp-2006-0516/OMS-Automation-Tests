"""数据驱动加载器：从 YAML / JSON / Excel 读取测试数据，供 pytest.mark.parametrize 使用。"""
import json
from pathlib import Path

import yaml
from config.config import DATA_DIR
from common.logger import log


def load_yaml(name: str):
    path = DATA_DIR / name
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    log.info(f"加载 YAML 数据: {path}")
    return data


def load_json(name: str):
    path = DATA_DIR / name
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    log.info(f"加载 JSON 数据: {path}")
    return data


def load_excel(name: str, sheet: str = "Sheet1"):
    """返回列表字典：[{表头: 值}, ...]，同样可用于参数化。"""
    from openpyxl import load_workbook
    path = DATA_DIR / name
    wb = load_workbook(path, data_only=True)
    ws = wb[sheet] if sheet in wb.sheetnames else wb.active
    rows = list(ws.iter_rows(values_only=True))
    headers = [str(h).strip() for h in rows[0]]
    result = [dict(zip(headers, row)) for row in rows[1:] if any(c is not None for c in row)]
    log.info(f"加载 Excel 数据: {path}, 共 {len(result)} 行")
    return result


def as_params(data, keys):
    """把 [{...}, ...] 转成 pytest 参数化元组列表。"""
    return [tuple(item[k] for k in keys) for item in data]
