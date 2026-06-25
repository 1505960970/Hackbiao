"""
Fine ICP MCP Server
聚焦 ICP 备案查询功能，支持：
- 域名查备案（domain -> ICP 备案号、主办单位、备案类型）
- 备案号查主体（ICP 备案号 -> 主办单位、网站列表）
- 公司名查备案（主办单位 -> 所有备案域名）
- 批量域名备案查询
- APP/小程序/快应用备案查询

数据源：ICP_Query 本地服务 (localhost:16181)
备用源：接口盒子 API

自动管理：启动时自动拉起 icpApi.exe，退出时自动关闭。
"""

import asyncio
import atexit
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

# ============================================================
# 路径配置
# ============================================================

TOOL_DIR = Path(os.path.abspath(__file__)).parent
ICP_API_EXE = TOOL_DIR / "icpApi.exe"
PROXY_FETCHER = TOOL_DIR / "proxy_fetcher.py"

# ============================================================
# MCP Server 实例
# ============================================================

mcp = FastMCP(
    "Fine-ICP-MCP",
    instructions=(
        "ICP 备案查询 MCP 服务器。支持域名查备案、备案号查主体、公司名查备案、"
        "批量查询、APP/小程序/快应用备案查询。"
        "自动管理 ICP_Query 服务，无需手动启动 icpApi.exe。"
    ),
)


# ============================================================
# 服务管理（自动启停）：proxy_fetcher → icpApi
# ============================================================

_icp_process: subprocess.Popen | None = None
_proxy_fetcher_process: subprocess.Popen | None = None


def _start_service(exe_path: Path | str, name: str, cwd: Path, args: list[str] | None = None) -> subprocess.Popen | None:
    """通用子进程启动"""
    exe = Path(exe_path)
    if not exe.exists():
        print(f"[WARN] 未找到 {name}: {exe}")
        return None
    try:
        cmd = [str(exe)] if not args else args + [str(exe)]
        proc = subprocess.Popen(
            cmd,
            cwd=str(cwd),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        return proc
    except Exception as e:
        print(f"[WARN] 启动 {name} 失败: {e}")
        return None


def _stop_service(proc: subprocess.Popen | None, name: str):
    """通用子进程停止"""
    if proc:
        try:
            proc.terminate()
            proc.wait(timeout=5)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass


async def _check_port_in_use(port: int) -> bool:
    """检查端口是否已被占用（且服务正常响应）"""
    try:
        async with httpx.AsyncClient(verify=False, timeout=3) as client:
            resp = await client.get(f"http://127.0.0.1:{port}/query/web",
                params={"search": "test", "pageSize": 1})
            return resp.status_code == 200
    except Exception:
        return False


async def _wait_for_port(port: int, max_wait: int = 30) -> bool:
    """等待端口就绪"""
    for _ in range(max_wait):
        if await _check_port_in_use(port):
            return True
        await asyncio.sleep(1)
    return False


async def _wait_for_http(url: str, max_wait: int = 15) -> bool:
    """等待 HTTP 端点就绪"""
    for _ in range(max_wait):
        try:
            async with httpx.AsyncClient(verify=False, timeout=2) as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    return True
        except Exception:
            pass
        await asyncio.sleep(1)
    return False


def _cleanup_all():
    """退出时停止所有服务"""
    global _icp_process, _proxy_fetcher_process
    _stop_service(_icp_process, "icpApi")
    _stop_service(_proxy_fetcher_process, "proxy_fetcher")
    print("\n所有服务已关闭")


atexit.register(_cleanup_all)


# ============================================================
# ICP 查询引擎
# ============================================================


class ICPQueryEngine:
    """ICP 备案查询引擎，支持多数据源"""

    LOCAL_API = "http://127.0.0.1:16181"

    APIHZ_ICP = "https://cn.apihz.cn/api/wangzhan/icp.php"
    APIHZ_ID = "88888888"
    APIHZ_KEY = "15he5h15ty854j5sr152hs2"

    @staticmethod
    async def query_icp(
        keyword: str,
        query_type: str = "web",
        page: int = 1,
        page_size: int = 20,
    ) -> dict[str, Any]:
        """查询 ICP 备案信息（多源容错）"""
        keyword = keyword.strip()

        result = await ICPQueryEngine._query_local(keyword, query_type, page, page_size)
        if result.get("success"):
            return result

        if query_type == "web" and ICPQueryEngine._is_domain(keyword):
            result = await ICPQueryEngine._query_apihz(keyword)
            if result.get("success"):
                return result

        return {
            "success": False,
            "keyword": keyword,
            "error": result.get("error", "查询失败，请确认 ICP_Query 服务是否运行"),
            "hint": "请先启动 ICP_Query 服务（icpApi.exe）",
        }

    @staticmethod
    def _is_domain(s: str) -> bool:
        return bool(re.match(r'^[a-zA-Z0-9]([a-zA-Z0-9\-]*[a-zA-Z0-9])?(\.[a-zA-Z]{2,})+$', s))

    @staticmethod
    async def _query_local(
        keyword: str,
        query_type: str = "web",
        page: int = 1,
        page_size: int = 20,
    ) -> dict[str, Any]:
        try:
            params = {"search": keyword, "pageNum": page, "pageSize": page_size}
            async with httpx.AsyncClient(verify=False, timeout=30) as client:
                resp = await client.get(
                    f"{ICPQueryEngine.LOCAL_API}/query/{query_type}",
                    params=params,
                )
                if resp.status_code == 200:
                    raw = resp.json()
                    params_data = raw.get("params", {})
                    return {
                        "success": True,
                        "keyword": keyword,
                        "data": {
                            "list": params_data.get("list", []),
                            "total": params_data.get("total", 0),
                            "pages": params_data.get("pages", 0),
                            "pageNum": params_data.get("pageNum", 1),
                        },
                        "source": "工信部实时查询",
                        "query_type": query_type,
                    }
                return {"success": False, "error": f"本地服务返回 {resp.status_code}"}
        except httpx.ConnectError:
            return {"success": False, "error": "ICP_Query 本地服务未运行 (localhost:16181)"}
        except Exception as e:
            return {"success": False, "error": f"本地服务异常：{str(e)}"}

    @staticmethod
    async def _query_apihz(domain: str) -> dict[str, Any]:
        try:
            params = {"id": ICPQueryEngine.APIHZ_ID, "key": ICPQueryEngine.APIHZ_KEY, "domain": domain, "hctype": 0}
            async with httpx.AsyncClient(verify=False, timeout=20) as client:
                resp = await client.get(ICPQueryEngine.APIHZ_ICP, params=params)
                data = resp.json()
            if data.get("code") == 200:
                return {
                    "success": True, "keyword": domain,
                    "data": {
                        "domain": data.get("domain", domain),
                        "serviceLicence": data.get("icp", ""),
                        "unitName": data.get("unit", ""),
                        "updateRecordTime": data.get("time", ""),
                    },
                    "source": "接口盒子API(备用)", "query_type": "web",
                }
            return {"success": False, "error": data.get("msg", "接口盒子查询失败")}
        except Exception as e:
            return {"success": False, "error": f"接口盒子异常：{str(e)}"}


# ============================================================
# 结果格式化
# ============================================================


def format_local_results(data: dict, keyword: str, query_type: str) -> str:
    total = data.get("total", 0)
    pages = data.get("pages", 0)
    page_num = data.get("pageNum", 1)
    items = data.get("list", [])

    type_names = {"web": "网站域名", "app": "APP", "mapp": "小程序", "kapp": "快应用"}
    type_label = type_names.get(query_type, query_type)

    output = f"ICP 备案查询结果 [{type_label}]\n"
    output += f"关键词：{keyword}\n"
    output += f"共 {total} 条记录，第 {page_num}/{pages} 页\n"
    output += "=" * 60 + "\n\n"

    for i, item in enumerate(items, 1):
        output += f"[{i}] {item.get('unitName', '-')}\n"
        output += f"  域名：{item.get('domain', '-')}\n"
        output += f"  主体备案号：{item.get('mainLicence', '-')}\n"
        output += f"  网站备案号：{item.get('serviceLicence', '-')}\n"
        output += f"  主办性质：{item.get('natureName', '-')}\n"
        output += f"  审核时间：{item.get('updateRecordTime', '-')}\n"
        output += f"  限制接入：{item.get('limitAccess', '-')}\n"
        output += "\n"

    if not items:
        output += "未找到相关备案信息\n"

    return output


def format_apihz_results(data: dict, keyword: str) -> str:
    output = "ICP 备案查询结果 [接口盒子]\n"
    output += f"关键词：{keyword}\n"
    output += "=" * 60 + "\n\n"
    output += f"  域名：{data.get('domain', '-')}\n"
    output += f"  ICP 备案号：{data.get('serviceLicence', '-')}\n"
    output += f"  主办单位：{data.get('unitName', '-')}\n"
    output += f"  审核时间：{data.get('updateRecordTime', '-')}\n"
    return output


# ============================================================
# MCP 工具定义
# ============================================================


@mcp.tool()
async def icp_query(
    keyword: str,
    query_type: str = "web",
    page: int = 1,
    page_size: int = 20,
) -> str:
    """查询 ICP 备案信息（支持域名、备案号、公司名、APP名）

    Args:
        keyword: 查询关键词，如 baidu.com、京ICP备05030554号、百度在线网络技术（北京）有限公司
        query_type: 查询类型 - web(网站/域名), app(APP), mapp(小程序), kapp(快应用)
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    result = await ICPQueryEngine.query_icp(keyword, query_type, page, page_size)

    if not result.get("success"):
        return f"查询失败：{result.get('error', '未知错误')}\n提示：{result.get('hint', '')}"

    source = result.get("source")
    if source == "工信部实时查询":
        return format_local_results(result["data"], keyword, query_type)
    elif source == "接口盒子API(备用)":
        return format_apihz_results(result["data"], keyword)
    return json.dumps(result, indent=2, ensure_ascii=False)


@mcp.tool()
async def icp_batch_query(
    domains: str,
    query_type: str = "web",
) -> str:
    """批量查询多个域名/关键词的 ICP 备案信息

    Args:
        domains: 域名或关键词列表，逗号或换行分隔，如 "baidu.com,taobao.com,tencent.com"
        query_type: 查询类型 - web, app, mapp, kapp
    """
    domain_list = re.split(r'[,\n;]+', domains)
    domain_list = [d.strip() for d in domain_list if d.strip()]

    if not domain_list:
        return "错误：未提供有效域名"
    if len(domain_list) > 20:
        return f"错误：单次最多查询 20 个，当前 {len(domain_list)} 个"

    output = f"批量 ICP 备案查询（共 {len(domain_list)} 个）\n"
    output += "=" * 60 + "\n\n"

    for i, keyword in enumerate(domain_list, 1):
        result = await ICPQueryEngine.query_icp(keyword, query_type)
        source = result.get("source", "unknown")

        output += f"[{i}/{len(domain_list)}] {keyword} (来源: {source})\n"
        if result.get("success"):
            if source == "工信部实时查询":
                data = result["data"]
                for item in data.get("list", [])[:3]:
                    output += f"  主办单位：{item.get('unitName', '-')}\n"
                    output += f"  备案号：{item.get('serviceLicence', '-')}\n"
                if not data.get("list"):
                    output += "  未找到备案信息\n"
            elif source == "apihz":
                data = result["data"]
                output += f"  主办单位：{data.get('unitName', '-')}\n"
                output += f"  备案号：{data.get('serviceLicence', '-')}\n"
        else:
            output += f"  查询失败：{result.get('error', '未知错误')}\n"
        output += "\n"

        if i < len(domain_list):
            await asyncio.sleep(1.5)

    return output


@mcp.tool()
async def icp_query_app(
    keyword: str,
    query_type: str = "mapp",
    page: int = 1,
    page_size: int = 20,
) -> str:
    """查询 APP/小程序/快应用 的 ICP 备案信息

    Args:
        keyword: APP/小程序名称，如 微信、支付宝、抖音
        query_type: 查询类型 - app(APP), mapp(小程序), kapp(快应用)
        page: 页码，默认1
        page_size: 每页数量，默认20
    """
    result = await ICPQueryEngine.query_icp(keyword, query_type, page, page_size)
    if not result.get("success"):
        return f"查询失败：{result.get('error', '未知错误')}\n提示：{result.get('hint', '')}"
    if result.get("source") == "icp_query_local":
        return format_local_results(result["data"], keyword, query_type)
    return json.dumps(result, indent=2, ensure_ascii=False)


@mcp.tool()
async def icp_check_service() -> str:
    """检查 ICP 查询服务状态和可用性"""
    lines = ["ICP 备案查询服务状态\n"]
    lines.append("=" * 50)

    try:
        async with httpx.AsyncClient(verify=False, timeout=5) as client:
            resp = await client.get(f"{ICPQueryEngine.LOCAL_API}/query/web", params={"search": "test", "pageSize": 1})
            if resp.status_code == 200:
                lines.append("  ICP_Query 本地服务：正常 (localhost:16181)")
            else:
                lines.append(f"  ICP_Query 本地服务：异常 (HTTP {resp.status_code})")
    except httpx.ConnectError:
        lines.append("  ICP_Query 本地服务：未运行")
    except Exception as e:
        lines.append(f"  ICP_Query 本地服务：{str(e)}")

    try:
        async with httpx.AsyncClient(verify=False, timeout=10) as client:
            resp = await client.get(
                ICPQueryEngine.APIHZ_ICP,
                params={"id": ICPQueryEngine.APIHZ_ID, "key": ICPQueryEngine.APIHZ_KEY, "domain": "baidu.com"},
            )
            data = resp.json()
            if data.get("code") == 200:
                lines.append(f"  接口盒子 API：正常 (ICP: {data.get('icp', '-')})")
            else:
                lines.append(f"  接口盒子 API：异常 ({data.get('msg', '未知错误')})")
    except Exception:
        lines.append("  接口盒子 API：连接失败")

    lines.append("\n  支持功能：")
    lines.append("    - icp_query：查询域名/备案号/公司名的备案信息")
    lines.append("    - icp_batch_query：批量查询多个域名的备案信息")
    lines.append("    - icp_query_app：查询 APP/小程序/快应用备案信息")
    lines.append("    - icp_check_service：检查服务状态")

    return "\n".join(lines)


# ============================================================
# 启动
# ============================================================

if __name__ == "__main__":
    print("Fine ICP MCP Server 启动中...")
    print(f"工作目录：{TOOL_DIR}")
    print()

    # === 阶段 1：启动代理池 ===
    if PROXY_FETCHER.exists():
        print("[1/2] 启动代理池...")
        _proxy_fetcher_process = _start_service(str(PROXY_FETCHER), "proxy_fetcher", TOOL_DIR, args=[sys.executable])
        if _proxy_fetcher_process:
            proxy_ready = asyncio.run(_wait_for_http("http://127.0.0.1:10088/api/status"))
            if proxy_ready:
                print("  代理池已就绪 (http://127.0.0.1:10088)")
            else:
                print("  [WARN] 代理池启动超时（可能还在拉取代理），ICP 查询将不使用代理")
        else:
            print("  [WARN] 代理池启动失败，ICP 查询将不使用代理")
    else:
        print("[1/2] proxy_fetcher.py 未安装，跳过")

    # === 阶段 2：启动 icpApi ===
    print("[2/2] 启动 ICP_Query 服务...")
    
    # 先检查是否已有 icpApi 在运行
    port_ready = asyncio.run(_check_port_in_use(16181))
    if port_ready:
        print("  ICP_Query 已在运行 (localhost:16181)，复用现有进程")
        _icp_process = None  # 不接管，退出时也不杀
    else:
        _icp_process = _start_service(ICP_API_EXE, "icpApi", TOOL_DIR)
        if _icp_process:
            ready = asyncio.run(_wait_for_port(16181))
            if ready:
                print("  ICP_Query 已就绪 (localhost:16181)")
            else:
                print("  [WARN] ICP_Query 启动超时，将使用备用 API")
        else:
            print("  [WARN] ICP_Query 未启动，将使用备用 API")

    print()
    mcp.run()
