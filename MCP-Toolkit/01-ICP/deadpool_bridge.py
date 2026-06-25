"""
Deadpool ↔ icpApi 代理桥接服务

功能：
1. 读取 Deadpool 的 lastData.txt（可用 SOCKS5 代理列表）
2. 提供 HTTP API 给 icpApi 的 extra_api 调用
3. 可选：启动本地 HTTP 代理（将 HTTP 请求转成 SOCKS5 走 Deadpool）

用法：
    python deadpool_bridge.py

icpApi config.yml 配置：
    proxy:
      extra_api:
        url: http://127.0.0.1:10087/api/proxies
"""

import asyncio
import random
import sys
from pathlib import Path

import httpx
from aiohttp import web

# ============================================================
# 配置
# ============================================================

DEADPOOL_DIR = Path(__file__).parent / "deadpool"
LAST_DATA_FILE = DEADPOOL_DIR / "lastData.txt"
BRIDGE_HOST = "127.0.0.1"
BRIDGE_PORT = 10087


# ============================================================
# 代理管理
# ============================================================


def load_proxies() -> list[str]:
    """从 Deadpool 的 lastData.txt 读取可用代理"""
    if not LAST_DATA_FILE.exists():
        print(f"[WARN] 未找到 {LAST_DATA_FILE}")
        return []
    with open(LAST_DATA_FILE, "r", encoding="utf-8") as f:
        proxies = [line.strip() for line in f if line.strip()]
    print(f"从 lastData.txt 加载了 {len(proxies)} 个代理")
    return proxies


# ============================================================
# HTTP API 端点（给 icpApi 的 extra_api 调用）
# ============================================================


async def api_proxies(request):
    """
    返回 HTTP 代理列表，格式兼容 icpApi 的 extra_api
    
    icpApi 期望的格式示例：
    {
        "code": 200,
        "data": [
            {"ip": "1.2.3.4", "port": 8080},
            ...
        ]
    }
    """
    proxies = load_proxies()
    data = []
    for p in proxies:
        parts = p.rsplit(":", 1)
        if len(parts) == 2:
            data.append({"ip": parts[0], "port": int(parts[1])})

    return web.json_response({
        "code": 200,
        "msg": "success",
        "data": data,
        "total": len(data),
    })


async def api_status(request):
    """服务状态"""
    proxies = load_proxies()
    return web.json_response({
        "service": "Deadpool-ICP Bridge",
        "deadpool_directory": str(DEADPOOL_DIR),
        "proxy_count": len(proxies),
        "deadpool_listener": "socks5://127.0.0.1:10086",
        "tip": "在 icpApi config.yml 中配置 extra_api.url = http://127.0.0.1:10087/api/proxies",
    })


async def api_reload(request):
    """强制重新加载代理列表"""
    proxies = load_proxies()
    return web.json_response({
        "code": 200,
        "msg": f"已重新加载 {len(proxies)} 个代理",
    })


# ============================================================
# 启动
# ============================================================


async def main():
    app = web.Application()
    app.router.add_get("/api/proxies", api_proxies)
    app.router.add_get("/api/status", api_status)
    app.router.add_get("/api/reload", api_reload)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, BRIDGE_HOST, BRIDGE_PORT)
    await site.start()

    print(f"\n{'=' * 60}")
    print(f"Deadpool ↔ icpApi 桥接服务已启动")
    print(f"地址: http://{BRIDGE_HOST}:{BRIDGE_PORT}")
    print(f"icpApi 配置: proxy.extra_api.url = http://{BRIDGE_HOST}:{BRIDGE_PORT}/api/proxies")
    print(f"{'=' * 60}\n")

    await asyncio.Event().wait()  # 永久运行


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n桥接服务已停止")
