"""
Dirsearch MCP Server (SSE 模式)
目录扫描和 403 绕过工具，支持：
- 目录枚举扫描
- 403 状态码绕过
- JS 文件中的 URL 提取
- 目录指纹识别

启动方式：python dirsearch_mcp_server_sse.py
mcp.json 配置：
{
  "mcpServers": {
    "mcp_Dirsearch": {
      "url": "http://127.0.0.1:8093/sse"
    }
  }
}
"""

import asyncio
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

# ============================================================
# 路径配置
# ============================================================

TOOL_DIR = Path(os.path.abspath(__file__)).parent
DIRSEARCH_PY = TOOL_DIR / "dirsearch.py"
SINGLE_403PASS_PY = TOOL_DIR / "single_403pass.py"
REPORTS_DIR = TOOL_DIR / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

# ============================================================
# FastMCP SSE 实例
# ============================================================

mcp = FastMCP(
    name="Dirsearch",
    instructions="目录扫描和 403 绕过工具。使用 dir_scan 进行目录枚举，使用 bypass_403 绕过 403 限制。",
    host="127.0.0.1",
    port=8093,
    sse_path="/sse",
    message_path="/messages/",
)


# ============================================================
# 工具函数
# ============================================================

async def run_dirsearch_async(
    url: str,
    wordlist: str | None = None,
    threads: int = 10,
    timeout: int = 5,
    extensions: str | None = None,
    user_agent: str | None = None,
    cookie: str | None = None,
    headers: dict[str, str] | None = None,
    exclude_status_codes: str | None = None,
    timeout_seconds: int = 300,
) -> dict[str, Any]:
    """使用 asyncio.to_thread 在线程池中执行 dirsearch，避免阻塞事件循环"""
    cmd = [
        sys.executable,
        str(DIRSEARCH_PY),
        "-u", url,
        "-t", str(threads),
        "--timeout", str(timeout),
    ]

    if wordlist:
        cmd.extend(["-w", wordlist])
    if extensions:
        cmd.extend(["-e", extensions])
    if user_agent:
        cmd.extend(["--user-agent", user_agent])
    if cookie:
        cmd.extend(["--cookie", cookie])
    if headers:
        for k, v in headers.items():
            cmd.extend(["-H", f"{k}: {v}"])
    if exclude_status_codes:
        cmd.extend(["--exclude-statuses", exclude_status_codes])

    def _run():
        result = subprocess.run(
            cmd,
            cwd=str(TOOL_DIR),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
        return result

    result = await asyncio.to_thread(_run)

    # 解析输出
    results = []
    in_result = False
    for line in result.stdout.split("\n"):
        line = line.strip()
        if line.startswith("[") and "]" in line:
            in_result = True
        if in_result and line and not line.startswith("[") and " " in line:
            parts = line.split(None, 2)
            if len(parts) >= 3:
                status = parts[0].strip()
                content_len = parts[1].strip()
                path = parts[2].strip()
                if status.isdigit():
                    results.append({
                        "status": int(status),
                        "content_length": content_len,
                        "path": path,
                    })
            elif len(parts) == 2 and parts[0].isdigit():
                results.append({
                    "status": int(parts[0]),
                    "content_length": parts[1],
                    "path": "",
                })

    return {
        "url": url,
        "returncode": result.returncode,
        "total_found": len(results),
        "results": results,
        "stderr": result.stderr[-500:] if result.stderr else "",
    }


async def bypass_403_single_async(url: str, path: str) -> dict[str, Any]:
    """对单个路径进行 403 绕过"""
    cmd = [
        sys.executable,
        str(SINGLE_403PASS_PY),
        "-u", f"{url.rstrip('/')}/{path.lstrip('/')}",
    ]

    def _run():
        return subprocess.run(
            cmd,
            cwd=str(TOOL_DIR),
            capture_output=True,
            text=True,
            timeout=60,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )

    result = await asyncio.to_thread(_run)

    bypass_results = []
    for line in result.stdout.split("\n"):
        line = line.strip()
        if line.startswith("["):
            parts = re.split(r"\s{2,}", line)
            if len(parts) >= 2:
                bypass_results.append({
                    "method": parts[0].strip("[] "),
                    "url": parts[1] if len(parts) > 1 else "",
                })

    return {
        "url": url,
        "path": path,
        "bypassed": len(bypass_results) > 0,
        "bypass_results": bypass_results,
        "stdout": result.stdout[-1000:],
    }


# ============================================================
# MCP 工具注册
# ============================================================

@mcp.tool()
async def dir_scan(
    url: str,
    wordlist: str | None = None,
    threads: int = 10,
    timeout: int = 5,
    extensions: str = "php,asp,aspx,jsp,html,htm,js,css,zip,tar,gz,sql,ini,xml,json,yaml,yml,conf,config,md,txt",
    timeout_seconds: int = 300,
) -> str:
    """
    执行目录扫描。

    参数:
        url: 目标 URL
        wordlist: 字典路径，默认使用内置 dicc.txt
        threads: 并发线程数，默认 10
        timeout: 请求超时秒数，默认 5
        extensions: 扩展名，默认常见后端后缀
        timeout_seconds: 扫描总超时，默认 300 秒
    """
    if wordlist is None:
        wordlist = str(TOOL_DIR / "db" / "dicc.txt")

    result = await run_dirsearch_async(
        url=url,
        wordlist=wordlist,
        threads=threads,
        timeout=timeout,
        extensions=extensions,
        timeout_seconds=timeout_seconds,
    )

    if result["total_found"] == 0:
        return f"扫描完成，未发现有效路径。stderr: {result['stderr']}"

    lines = [f"# 扫描结果共 {result['total_found']} 条\n"]
    lines.append(f"| 状态码 | 大小 | 路径 |")
    lines.append("|--------|------|------|")
    for r in result["results"]:
        lines.append(f"| {r['status']} | {r['content_length']} | {r['path']} |")

    return "\n".join(lines)


@mcp.tool()
async def bypass_403(url: str, path: str) -> str:
    """
    对 403 禁止访问的路径进行绕过测试。

    参数:
        url: 目标站点 URL
        path: 被 403 拦截的路径
    """
    result = await bypass_403_single_async(url, path)
    if result["bypassed"]:
        lines = [f"# 绕过成功！共 {len(result['bypass_results'])} 种方法\n"]
        for r in result["bypass_results"]:
            lines.append(f"- **{r['method']}**: {r['url']}")
        return "\n".join(lines)
    else:
        return f"未找到有效的 403 绕过方法。输出:\n{result['stdout']}"


@mcp.tool()
async def dir_scan_with_bypass(
    url: str,
    wordlist: str | None = None,
    threads: int = 10,
    timeout: int = 5,
    extensions: str = "php,asp,aspx,jsp,html,htm",
    timeout_seconds: int = 300,
) -> str:
    """
    扫描并自动对 403 路径进行绕过尝试。

    参数:
        url: 目标 URL
        wordlist: 字典路径
        threads: 并发线程数
        timeout: 请求超时
        extensions: 扩展名
        timeout_seconds: 总超时
    """
    scan_result = await run_dirsearch_async(
        url=url,
        wordlist=wordlist,
        threads=threads,
        timeout=timeout,
        extensions=extensions,
        timeout_seconds=timeout_seconds,
    )

    lines = [f"# 扫描结果（{scan_result['total_found']} 条）\n"]
    for r in scan_result["results"]:
        lines.append(f"| {r['status']} | {r['content_length']} | {r['path']} |")

        if r["status"] == 403 and r["path"]:
            path_only = r["path"].split()[0] if r["path"] else ""
            if path_only:
                bypass_result = await bypass_403_single_async(url, path_only)
                if bypass_result["bypassed"]:
                    lines.append(f"  → 403 绕过成功: {bypass_result['bypass_results'][0]['method']}")

    return "\n".join(lines)


@mcp.tool()
def get_available_wordlists() -> str:
    """
    获取可用的字典列表。
    """
    db_dir = TOOL_DIR / "db"
    wordlists = []
    if db_dir.exists():
        for f in sorted(db_dir.glob("*.txt")):
            size = f.stat().st_size
            wordlists.append(f"- **{f.name}** ({size:,} bytes)")

    if not wordlists:
        return "未找到字典文件"

    return "## 可用字典\n" + "\n".join(wordlists)


@mcp.tool()
def check_dirsearch_status() -> str:
    """
    检查 Dirsearch 工具状态。
    """
    checks = []
    ok = "✅"
    fail = "❌"

    checks.append(f"{ok if DIRSEARCH_PY.exists() else fail} dirsearch.py: {'存在' if DIRSEARCH_PY.exists() else '不存在'}")
    checks.append(f"{ok if SINGLE_403PASS_PY.exists() else fail} single_403pass.py: {'存在' if SINGLE_403PASS_PY.exists() else '不存在'}")
    checks.append(f"{ok if REPORTS_DIR.exists() else fail} reports 目录: {'存在' if REPORTS_DIR.exists() else '不存在'}")

    db_dir = TOOL_DIR / "db"
    wordlist_count = len(list(db_dir.glob("*.txt"))) if db_dir.exists() else 0
    checks.append(f"{ok if wordlist_count > 0 else fail} 字典数量: {wordlist_count}")

    return "## Dirsearch 工具状态\n\n" + "\n".join(checks)


# ============================================================
# 启动 SSE 服务器
# ============================================================

if __name__ == "__main__":
    print("=" * 50)
    print("Dirsearch MCP Server (SSE Mode)")
    print(f"端口: 8093")
    print(f"SSE 端点: http://127.0.0.1:8093/sse")
    print(f"MCP 配置: {{\"url\": \"http://127.0.0.1:8093/sse\"}}")
    print("=" * 50)
    asyncio.run(mcp.run_sse_async())
