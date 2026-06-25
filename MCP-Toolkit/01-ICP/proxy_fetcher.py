"""
proxy_fetcher.py — SOCKS5 代理池（FOFA 来源）
拉取后直接入池，不验证。icpApi 自行尝试。
"""
import asyncio, time, threading, random, json, base64, logging
from http.server import HTTPServer, BaseHTTPRequestHandler

import httpx
import socksio  # httpx SOCKS5 支持

# ===================== 配置 =====================
FOFA_API_URL  = "https://fafaapi.ccwu.cc:8443/api/v1/search/all"
FOFA_API_KEY  = "8213751ffbf0b983d473b628e9262b1e"
FOFA_QUERY    = 'protocol=="socks5" && country=="CN"'
BATCH_SIZE    = 5000

POOL_MAX      = 5000
POOL_LOW      = 1000
REFRESH_SEC   = 600          # 10 分钟刷新一次

LISTEN_HOST   = "127.0.0.1"
LISTEN_PORT   = 10088

# ===================== 日志 =====================
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("proxy_fetcher")

# ===================== 全局状态 =====================
_lock = threading.Lock()
proxy_pool = []       # ["socks5://ip:port", ...]
fetching = False

# ===================== FOFA 拉取 =====================
def _fetch_fofa_sync() -> list:
    """同步拉取一批 SOCKS5 代理（不做验证，直接入池）"""
    q = base64.b64encode(FOFA_QUERY.encode()).decode()
    results = []
    try:
        resp = httpx.get(
            FOFA_API_URL,
            params={"key": FOFA_API_KEY, "qbase64": q, "size": min(BATCH_SIZE, 5000), "page": 1},
            timeout=20, verify=False,
        )
        data = resp.json()
        if data.get("error"):
            logger.warning("FOFA 查询失败: %s", data.get("errmsg"))
            return []
        for row in data.get("results", []):
            ip, port = row[1], row[2]
            results.append(f"socks5://{ip}:{port}")
        logger.info("从 FOFA 拉取到 %d 个代理", len(results))
    except Exception as e:
        logger.error("FOFA 请求异常: %s", e)
    return results

# ===================== 补充循环 =====================
def _ensure_loop():
    global fetching
    while True:
        try:
            with _lock:
                pool_size = len(proxy_pool)

            if pool_size < POOL_LOW and not fetching:
                fetching = True
                logger.info("池中仅 %d 个，从 FOFA 拉取...", pool_size)

                new_proxies = _fetch_fofa_sync()
                if new_proxies:
                    with _lock:
                        existing = set(proxy_pool)
                        added = [p for p in new_proxies if p not in existing]
                        proxy_pool.extend(added)
                        # 超出上限时淘汰最旧的
                        if len(proxy_pool) > POOL_MAX:
                            proxy_pool[:] = proxy_pool[len(proxy_pool) - POOL_MAX:]
                    logger.info("新增 %d 个，池中总计 %d 个", len(added), len(proxy_pool))
                else:
                    logger.warning("FOFA 未返回数据，60s 后重试")

                fetching = False

        except Exception as e:
            logger.error("循环异常: %s", e)
            fetching = False

        time.sleep(REFRESH_SEC)

# ===================== HTTP API =====================
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]

        if path == "/api/status":
            with _lock:
                self._json({"pool_size": len(proxy_pool), "fetching": fetching})

        elif path == "/api/proxies":
            count = 1
            if "?" in self.path:
                for p in self.path.split("?")[1].split("&"):
                    if p.startswith("count="):
                        count = min(int(p.split("=")[1]), 20)
            with _lock:
                pool = list(proxy_pool)
            if pool:
                picked = random.sample(pool, min(count, len(pool)))
            else:
                picked = []
            self._json({"count": len(picked), "proxies": picked})

        elif path == "/api/raw":
            with _lock:
                raw = list(proxy_pool)
            self._json({"count": len(raw), "proxies": raw})

        else:
            self._json({"error": "not found"}, 404)

    def _json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass

# ===================== 入口 =====================
def main():
    logger.info("代理池启动 — FOFA API: %s", FOFA_API_URL)

    # 先拉一批
    logger.info("首次拉取...")
    new = _fetch_fofa_sync()
    if new:
        proxy_pool.extend(new)
        logger.info("首次拉取 %d 个，池中 %d 个", len(new), len(proxy_pool))

    # HTTP API
    threading.Thread(target=lambda: HTTPServer((LISTEN_HOST, LISTEN_PORT), Handler).serve_forever(), daemon=True).start()
    logger.info("HTTP API: http://%s:%d/api/proxies", LISTEN_HOST, LISTEN_PORT)

    # 后台补充循环
    threading.Thread(target=_ensure_loop, daemon=True).start()

    # 保持主线程存活
    logger.info("代理池就绪，等待请求...")
    try:
        while True:
            time.sleep(60)
            with _lock:
                logger.info("池状态: %d 个代理", len(proxy_pool))
    except KeyboardInterrupt:
        logger.info("代理池停止")

if __name__ == "__main__":
    main()
