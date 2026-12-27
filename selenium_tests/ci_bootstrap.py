# -*- coding: utf-8 -*-
"""持续集成云端一键引导（GitHub REST API，无需 gh CLI / 无需访问 github.com 网页）。

用途：账号注册完成后，自动创建公开仓库并写入 5 个 Actions Secrets，
     使 .github/workflows/automated-tests.yml 的邮件通知步骤立即生效。

依赖：Python 标准库 + PyNaCl（仅用于加密 Secret 值；缺失时降级为打印填写清单）。
凭据：全部通过环境变量临时传入，不写入任何文件。

用法：
    GITHUB_TOKEN=ghp_xxx GITHUB_SMTP_PASSWORD=16位授权码 python ci_bootstrap.py
    GITHUB_TOKEN=ghp_xxx python ci_bootstrap.py --dry-run     # 只预演不写远端
    python ci_bootstrap.py --check                            # 只检查 API 连通与依赖

环境变量：
    GITHUB_TOKEN           必填，Personal Access Token（需 repo + workflow 权限）
    GITHUB_SMTP_PASSWORD   选填，QQ 邮箱 16 位授权码；不填只跳过该 Secret
    SMTP_USER              选填，发件邮箱，默认 2036401433@qq.com
    MAIL_TO                选填，收件邮箱，默认与 SMTP_USER 相同
    GITHUB_REPO            选填，仓库名，默认 OMS-Automation-Tests
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"
DEFAULT_REPO = "OMS-Automation-Tests"
UA = "OMS-Automation-Tests-CI-Bootstrap/1.0"


def _request(method: str, path: str, token: str | None = None, body=None):
    url = path if path.startswith("http") else API + path
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", UA)
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read().decode("utf-8", "ignore")
            return r.status, (json.loads(raw) if raw.strip() else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"message": raw[:300]}
    except Exception as e:
        return 0, {"message": f"{type(e).__name__}: {e}"}


def _seal(public_key: str, value: str) -> str | None:
    """用 libsodium sealed box 加密 Secret 值，返回 base64。"""
    try:
        from nacl import encoding, public  # type: ignore
    except ImportError:
        return None
    pk = public.PublicKey(public_key.encode("utf-8"), encoding.Base64Encoder())
    box = public.SealedBox(pk)
    return base64.b64encode(box.encrypt(value.encode("utf-8"))).decode("utf-8")


def secret_values() -> dict[str, str]:
    user = os.environ.get("SMTP_USER", "2036401433@qq.com")
    vals = {
        "SMTP_HOST": os.environ.get("SMTP_HOST", "smtp.qq.com"),
        "SMTP_PORT": os.environ.get("SMTP_PORT", "465"),
        "SMTP_USER": user,
        "MAIL_TO": os.environ.get("MAIL_TO", user),
    }
    pwd = os.environ.get("GITHUB_SMTP_PASSWORD") or os.environ.get("SMTP_PASSWORD")
    if pwd:
        vals["SMTP_PASSWORD"] = pwd
    return vals


def main() -> int:
    ap = argparse.ArgumentParser(description="GitHub 持续集成云端一键引导")
    ap.add_argument("--dry-run", action="store_true", help="只预演，不创建/写入任何远端数据")
    ap.add_argument("--check", action="store_true", help="只检查 API 连通性与加密依赖")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPO", DEFAULT_REPO))
    ap.add_argument("--token", default=os.environ.get("GITHUB_TOKEN", ""))
    args = ap.parse_args()

    print("=== 0) 环境自检 ===")
    st, d = _request("GET", "/rate_limit")
    print("  api.github.com 连通:", st, "| 剩余配额:", d.get("resources", {}).get("core", {}).get("remaining", "?"))
    try:
        import nacl  # noqa: F401
        print("  PyNaCl 加密依赖: 可用")
        can_seal = True
    except ImportError:
        print("  PyNaCl 加密依赖: 缺失（将降级为打印 Secrets 填写清单）")
        can_seal = False
    if args.check:
        return 0 if st == 200 else 1

    token = args.token.strip()
    if not token:
        print("\n[跳过] 未设置 GITHUB_TOKEN。用法见文件头部注释。")
        return 0

    dry = args.dry_run
    prefix = "[预演] " if dry else ""

    print("\n=== 1) 校验 Token ===")
    st, me = _request("GET", "/user", token)
    if st != 200 or "login" not in me:
        print("  Token 无效或权限不足:", st, me.get("message", "")[:200])
        return 1
    owner = me["login"]
    print("  账号:", owner)

    print("\n=== 2) 创建公开仓库 ===")
    st, repo = _request("GET", f"/repos/{owner}/{args.repo}", token)
    if st == 200:
        print("  仓库已存在:", repo.get("full_name"), "| private =", repo.get("private"))
    elif st == 404:
        body = {
            "name": args.repo,
            "description": "商品订单/仓库管理系统 Selenium 自动化测试（108 用例 · Allure · CI 邮件通知）",
            "private": False,  # GitHub Pages 免费版需要公开仓库
            "has_issues": True,
            "has_wiki": False,
            "auto_init": False,
        }
        if dry:
            print("  ", prefix, "POST /user/repos", {"name": args.repo, "private": False})
            repo = {"full_name": f"{owner}/{args.repo}"}
        else:
            st, repo = _request("POST", "/user/repos", token, body)
            if st not in (201, 422):
                print("  创建失败:", st, repo.get("message", "")[:200])
                return 1
            print("  已创建:", repo.get("full_name"), "|", repo.get("html_url", ""))
    else:
        print("  查询仓库失败:", st, repo.get("message", "")[:200])
        return 1

    full = repo.get("full_name") or f"{owner}/{args.repo}"

    print("\n=== 3) 写入 5 个 Actions Secrets ===")
    vals = secret_values()
    if "SMTP_PASSWORD" not in vals:
        print("  [提示] 未提供 GITHUB_SMTP_PASSWORD，SMTP_PASSWORD 将跳过（其余 4 个照常写入）。")
    st, keyinfo = _request("GET", f"/repos/{full}/actions/secrets/public-key", token)
    if st != 200 or not keyinfo.get("key"):
        print("  无法获取加密公钥:", st, keyinfo.get("message", "")[:200])
        return 1
    pub, key_id = keyinfo["key"], keyinfo["key_id"]

    for name in ("SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASSWORD", "MAIL_TO"):
        if name not in vals:
            print(f"  {name:16s} 跳过（未提供值）")
            continue
        sealed = _seal(pub, vals[name]) if can_seal else None
        if sealed is None:
            print(f"  {name:16s} 需网页手动填写（加密依赖缺失）")
            continue
        if dry:
            print(f"  {name:16s} {prefix}PUT 加密值（长度 {len(sealed)}）")
        else:
            code, r = _request(
                "PUT", f"/repos/{full}/actions/secrets/{name}", token,
                {"encrypted_value": sealed, "key_id": key_id},
            )
            ok = code in (201, 204)
            print(f"  {name:16s} {'成功' if ok else '失败 ' + str(code) + ' ' + str(r.get('message',''))[:120]}")

    print("\n=== 4) 后续（需在你本机执行，沙箱无法访问 github.com 网页/git） ===")
    print(f"  git remote add origin https://github.com/{full}.git   # 若尚未添加")
    print(f"  git push -u origin main                               # 或 GitHub Desktop 点「发布存储库」")
    print(f"  push 后 Actions 自动跑 108 条用例，并发送中文报告邮件到 {vals.get('MAIL_TO')}")
    print(f"  看板地址: https://{owner}.github.io/{args.repo}/dashboard.html")
    print("\n完成。未配置或异常均不会中断本地构建。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
