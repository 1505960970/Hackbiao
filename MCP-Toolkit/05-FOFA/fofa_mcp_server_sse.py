"""
FOFA MCP Server (SSE 模式)
网络空间测绘搜索引擎，通过 fofoapi.com 代理 API 访问 FOFA。

工具列表：
  fofa_search          — 全能搜索（域名/IP/标题/证书/内容/主机/统计/批量/翻页）
  fofa_account_info     — 账号信息 + VIP等级 + 剩余点数
  check_fofa_status     — 快速自检

用法示例：
  fofa_search(query='domain="mku.edu.cn"')
  fofa_search(ip="1.1.1.0/24", size=200)
  fofa_search(mode="host", host="mku.edu.cn")
  fofa_search(mode="stats", query='domain="baidu.com"')
  fofa_search(mode="batch", query='domain="a.com"|domain="b.com"')
  fofa_search(mode="next", query='domain="example.com"', next_token="xxx")

启动方式：python fofa_mcp_server_sse.py
mcp.json 配置：
{
  "mcpServers": {
    "FOFA": {
      "url": "http://127.0.0.1:8094/sse"
    }
  }
}
"""

import asyncio
import base64
import json
import os
import sys
from pathlib import Path
from typing import Any

import httpx
import yaml
from mcp.server.fastmcp import FastMCP

# ======== 路径及配置 ========
TOOL_DIR = Path(os.path.abspath(__file__)).parent
CONFIG_FILE = TOOL_DIR / "config.yml"

DEFAULT_EMAIL = "test@test.com"
DEFAULT_KEY = "plqo4oiqmpccu3bw85uc6d162w3qerd8"
DEFAULT_BASE = "https://fofoapi.com/api/v1"


class Config:
    def __init__(self):
        self.email, self.key, self.base = DEFAULT_EMAIL, DEFAULT_KEY, DEFAULT_BASE
        self.timeout, self.max_results = 30, 10000
        self._load()

    def _load(self):
        if CONFIG_FILE.exists():
            try:
                c = yaml.safe_load(open(CONFIG_FILE, encoding="utf-8"))
                if c:
                    self.email = c.get("email", DEFAULT_EMAIL)
                    self.key = c.get("api_key", DEFAULT_KEY)
                    self.base = c.get("base_url", DEFAULT_BASE)
                    self.timeout = c.get("timeout", 30)
                    self.max_results = c.get("max_results", 10000)
            except Exception:
                pass

    def save(self):
        yaml.dump({
            "email": self.email, "api_key": self.key,
            "base_url": self.base, "timeout": self.timeout,
            "max_results": self.max_results
        }, open(CONFIG_FILE, "w", encoding="utf-8"), default_flow_style=False)

    @property
    def ok(self) -> bool:
        return bool(self.email and self.key)


class Client:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.http = httpx.AsyncClient(timeout=cfg.timeout)

    def _url(self, ep: str) -> str:
        return f"{self.cfg.base}/{ep}"

    def _b64(self, s: str) -> str:
        return base64.b64encode(s.encode()).decode()

    async def _get(self, ep: str, **params):
        r = await self.http.get(self._url(ep), params=params)
        r.raise_for_status()
        return r.json()

    def _err(self, msg: str, **extra):
        return {"success": False, "error": msg, **extra}

    async def search(self, query: str, size=100, page=1,
               fields: str = "host,ip,port,title,domain,protocol,country,city,server",
               full=False) -> dict:
        params = {
            "email": self.cfg.email, "key": self.cfg.key,
            "qbase64": self._b64(query),
            "size": min(size, self.cfg.max_results), "page": page,
            "fields": fields,
        }
        if full:
            params["full"] = "true"
        try:
            d = await self._get("search/all", **params)
            if d.get("error"):
                return self._err(d.get("errmsg", "API error"), query=query)
            return {"success": True, "query": query, "size": d.get("size", 0),
                    "page": page, "total": d.get("total", 0),
                    "results": d.get("results", []), "fields": fields}
        except Exception as e:
            return self._err(str(e), query=query)

    async def stats(self, query: str) -> dict:
        params = {
            "email": self.cfg.email, "key": self.cfg.key,
            "qbase64": self._b64(query), "size": 0,
        }
        try:
            d = await self._get("search/all", **params)
            if d.get("error"):
                return self._err(d.get("errmsg", "API error"), query=query)
            return {"success": True, "query": query, "total": d.get("total", 0)}
        except Exception as e:
            return self._err(str(e), query=query)

    async def host_detail(self, host: str, detail=False) -> dict:
        params = {"email": self.cfg.email, "key": self.cfg.key, "host": host}
        if detail:
            params["detail"] = "true"
        try:
            d = await self._get("search/host/search", **params)
            if d.get("error"):
                return self._err(d.get("errmsg", "API error"), host=host)
            return {"success": True, "host": host,
                    "ip": d.get("ip"), "asn": d.get("asn"), "org": d.get("org"),
                    "country": f"{d.get('country_name','')}({d.get('country_code','')})",
                    "protocol": d.get("protocol", []), "port": d.get("port", []),
                    "category": d.get("category", []), "product": d.get("product", []),
                    "update_time": d.get("update_time")}
        except Exception as e:
            return self._err(str(e), host=host)

    async def host_stat(self, query: str) -> dict:
        try:
            d = await self._get("search/host/stat",
                          email=self.cfg.email, key=self.cfg.key,
                          qbase64=self._b64(query))
            if d.get("error"):
                return self._err(d.get("errmsg", "API error"), query=query)
            return {"success": True, "query": query, "total": d.get("total", 0),
                    "countries": d.get("countries", []),
                    "ports": d.get("ports", []),
                    "protocols": d.get("protocols", []),
                    "os": d.get("os", []),
                    "domains": d.get("domains", [])}
        except Exception as e:
            return self._err(str(e), query=query)

    async def search_next(self, query: str, size=100, next_token="",
                    full=False, fields="host,ip,port,title,domain") -> dict:
        params = {
            "email": self.cfg.email, "key": self.cfg.key,
            "qbase64": self._b64(query),
            "size": min(size, 10000), "fields": fields,
        }
        if next_token:
            params["next"] = next_token
        if full:
            params["full"] = "true"
        try:
            d = await self._get("search/next", **params)
            if d.get("error"):
                return self._err(d.get("errmsg", "API error"), query=query)
            return {"success": True, "query": query, "size": d.get("size", 0),
                    "total": d.get("total", 0), "next": d.get("next", ""),
                    "results": d.get("results", []), "fields": fields}
        except Exception as e:
            return self._err(str(e), query=query)

    async def account_info(self) -> dict:
        try:
            d = await self._get("info/my", email=self.cfg.email, key=self.cfg.key)
            if d.get("error"):
                return self._err(d.get("errmsg", "API error"))
            return {"success": True,
                    "email": d.get("email"), "username": d.get("username"),
                    "vip_level": d.get("vip_level", 0),
                    "isvip": d.get("isvip", False),
                    "fcoin": d.get("fcoin", 0),
                    "fofa_point": d.get("fofa_point", 0),
                    "remain_api_query": d.get("remain_api_query", 0),
                    "remain_api_data": d.get("remain_api_data", 0),
                    "fofacli_ver": d.get("fofacli_ver", "")}
        except Exception as e:
            return self._err(str(e))

    async def close(self):
        await self.http.aclose()


# ======== 格式化 ========

def fmt_table(results, fields: str, max_show=50) -> str:
    if not results:
        return "  无结果\n"

    flds = [f.strip() for f in fields.split(",")]
    out = []
    for i, row in enumerate(results[:max_show], 1):
        if isinstance(row, list):
            parts = []
            for j, f in enumerate(flds):
                if j < len(row) and row[j]:
                    parts.append(f"{f}={row[j]}")
            out.append(f"  [{i}] {' | '.join(parts)}")
        else:
            out.append(f"  [{i}] {row}")
    if len(results) > max_show:
        out.append(f"  ... 还有 {len(results) - max_show} 条，请用 page/next 翻页")
    return "\n".join(out) + "\n"


def fmt_account(d: dict) -> str:
    if not d.get("success"):
        return f"获取失败: {d.get('error')}"
    return (
        "FOFA 账号信息\n" + "=" * 50 + "\n"
        f"  邮箱: {d.get('email')}\n"
        f"  用户名: {d.get('username')}\n"
        f"  VIP: {'是' if d.get('isvip') else '否'} (Lv.{d.get('vip_level',0)})\n"
        f"  Fcoin: {d.get('fcoin')} | F点: {d.get('fofa_point')}\n"
        f"  剩余查询: {d.get('remain_api_query')}次 | 剩余数据: {d.get('remain_api_data')}条\n"
        f"  CLI: {d.get('fofacli_ver')}\n"
    )


# ======== FastMCP SSE 实例 ========

mcp = FastMCP(
    name="FOFA",
    instructions="FOFA 网络空间测绘 MCP — 全能搜索工具，支持域名/IP/标题/证书/内容搜索",
    host="127.0.0.1",
    port=8094,
    sse_path="/sse",
    message_path="/messages/",
)

cfg = Config()
cli = Client(cfg)


# ====== Tool 1: 全能搜索 ======
@mcp.tool()
async def fofa_search(
    mode: str = "search",
    query: str = "",
    domain: str = "",
    ip: str = "",
    title: str = "",
    cert: str = "",
    body_kw: str = "",
    icon: str = "",
    host: str = "",
    next_token: str = "",
    size: int = 100,
    page: int = 1,
    full: bool = False,
    fields: str = "host,ip,port,title,domain,protocol,country,city,server",
) -> str:
    """
    FOFA 全能搜索 — 一个工具覆盖所有搜索场景。

    参数说明：
      mode: 搜索模式
        - search (默认): 普通搜索
        - stats: 仅统计数量(不返回数据)
        - host: 主机聚合详情(VIP)
        - host_stat: 主机维度统计(VIP)
        - next: 连续翻页(VIP)

      query: FOFA 查询语法，如 domain="example.com"、ip="1.1.1.1"、port="80" 等
      domain/ip/title/cert/body_kw/icon: 便捷参数，自动构建 query
      host: mode=host 时的目标IP/域名
      next_token: mode=next 时的翻页token
      size: 返回条数(默认100)
      page: 页码(默认1)
      full: 搜索全部历史数据(消耗更多点数)
      fields: 返回字段(逗号分隔)

    示例:
      fofa_search(query='domain="mku.edu.cn"')
      fofa_search(ip="222.77.83.0/24", size=200)
      fofa_search(mode="stats", domain="baidu.com")
      fofa_search(mode="host", host="mku.edu.cn")
      fofa_search(title="后台管理", cert="阿里巴巴")
    """
    if not query and not host:
        parts = []
        if domain:
            parts.append(f'domain="{domain}"')
        if ip:
            parts.append(f'ip="{ip}"')
        if title:
            parts.append(f'title="{title}"')
        if cert:
            parts.append(f'cert="{cert}"')
        if body_kw:
            parts.append(f'body="{body_kw}"')
        if icon:
            parts.append(f'icon_hash="{icon}"')
        query = " && ".join(parts) if parts else query

    lines = []
    lines.append(f"FOFA {mode.upper()} 结果")
    lines.append("=" * 60)

    try:
        if mode == "stats":
            if not query:
                return "错误: stats 模式需要 query 参数"
            r = await cli.stats(query)
            if r["success"]:
                lines.append(f"查询: {query}")
                lines.append(f"总数: {r['total']:,}")
            else:
                lines.append(f"错误: {r['error']}")

        elif mode == "host":
            if not host:
                return "错误: host 模式需要 host 参数"
            r = await cli.host_detail(host, detail=full)
            if r["success"]:
                for k, v in r.items():
                    if k in ("success", "host"):
                        continue
                    if isinstance(v, list):
                        lines.append(f"{k}: {', '.join(str(x) for x in v)}")
                    else:
                        lines.append(f"{k}: {v}")
            else:
                lines.append(f"错误: {r['error']}")

        elif mode == "host_stat":
            if not query:
                return "错误: host_stat 模式需要 query 参数"
            r = await cli.host_stat(query)
            if r["success"]:
                lines.append(f"查询: {query} | 总数: {r.get('total',0):,}")
                for cat in ("countries", "ports", "protocols", "os", "domains"):
                    items = r.get(cat, [])
                    if items:
                        lines.append(f"\n[{cat}]")
                        for it in items[:15]:
                            if isinstance(it, dict):
                                lines.append(f"  {it.get('name',it.get('port','?'))}: {it.get('count',0):,}")
                            else:
                                lines.append(f"  {it}")
            else:
                lines.append(f"错误: {r['error']}")

        elif mode == "next":
            if not query:
                return "错误: next 模式需要 query 参数"
            r = await cli.search_next(query, size, next_token, full, fields)
            if r["success"]:
                lines.append(f"查询: {query} | 总数: {r.get('total',0):,}")
                lines.append(f"翻页Token: {r.get('next','无')}")
                lines.append("-" * 60)
                lines.append(fmt_table(r.get("results", []), fields))
            else:
                lines.append(f"错误: {r['error']}")

        else:
            if not query:
                return "错误: search 模式需要 query 参数"
            r = await cli.search(query, size, page, fields, full)
            if r["success"]:
                lines.append(f"查询: {query} | 总数: {r.get('total',0):,}")
                lines.append(f"页: {page} | 返回: {r.get('size',0)} 条")
                lines.append("-" * 60)
                lines.append(fmt_table(r.get("results", []), fields))
            else:
                lines.append(f"错误: {r['error']}")

    except Exception as e:
        lines.append(f"异常: {str(e)}")

    return "\n".join(lines)


# ====== Tool 2: 账号信息 ======
@mcp.tool()
async def fofa_account_info() -> str:
    """获取 FOFA 账号信息（VIP等级/F点余额/剩余查询次数等）"""
    return fmt_account(await cli.account_info())


# ====== Tool 3: 状态自检 ======
@mcp.tool()
async def check_fofa_status() -> str:
    """快速检查 FOFA 工具状态"""
    lines = ["FOFA 工具状态", "=" * 50]
    lines.append(f"API: {cfg.base}")
    lines.append(f"Email: {cfg.email}")
    lines.append(f"Key: {cfg.key[:8]}...")
    lines.append(f"Timeout: {cfg.timeout}s | Max: {cfg.max_results}")
    lines.append(f"Config: {'OK' if CONFIG_FILE.exists() else 'missing'}")
    if cfg.ok:
        try:
            info = await cli.account_info()
            lines.append(f"状态: {'已连接 (VIP Lv.' + str(info.get('vip_level',0)) + ')' if info.get('success') else '连接失败'}")
        except:
            lines.append("状态: 连接异常")
    else:
        lines.append("状态: 未配置")
    lines.append(f"\n当前时间仅 3 个工具: fofa_search / fofa_account_info / check_fofa_status")
    return "\n".join(lines)


# ======== 启动 SSE 服务器 ========
if __name__ == "__main__":
    print("=" * 50)
    print("FOFA MCP Server (SSE Mode)")
    print(f"端口: 8094")
    print(f"SSE 端点: http://127.0.0.1:8094/sse")
    print(f"API: {cfg.base} | Key: {cfg.key[:8]}...")
    print("=" * 50)
    asyncio.run(mcp.run_sse_async())
