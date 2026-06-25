"""
Dirsearch MCP Server
目录扫描和 403 绕过工具，支持：
- 目录枚举扫描
- 403 状态码绕过
- JS 文件中的 URL 提取
- 目录指纹识别

基于 dirsearch_bypass403 改造，增强 MCP 集成能力。
"""

import asyncio
import json
import os
import subprocess
import sys
import re
from pathlib import Path
from typing import Any, Optional

from mcp.server.fastmcp import FastMCP

# ============================================================
# 路径配置
# ============================================================

TOOL_DIR = Path(os.path.abspath(__file__)).parent
DIRSEARCH_PY = TOOL_DIR / "dirsearch.py"
SINGLE_403PASS_PY = TOOL_DIR / "single_403pass.py"
REPORTS_DIR = TOOL_DIR / "reports"

# ============================================================
# MCP Server 实例
# ============================================================

mcp = FastMCP(
    "Dirsearch-MCP",
    instructions=(
        "目录扫描和 403 绕过 MCP 服务器。"
        "支持目录枚举、403 绕过、JS URL 提取、指纹识别。"
    ),
)


# ============================================================
# Dirsearch 执行引擎
# ============================================================


class DirsearchEngine:
    """Dirsearch 执行引擎"""

    @staticmethod
    async def run_dirsearch(
        url: str,
        enable_bypass: bool = False,
        enable_jsfind: bool = False,
        enable_fingerprint: bool = False,
        threads: int = 10,
        timeout: int = 10,
        extensions: Optional[str] = None,
        wordlist: Optional[str] = None,
        max_recursion_depth: int = 0,
        user_agent: Optional[str] = None,
        headers: Optional[str] = None,
        proxy: Optional[str] = None,
    ) -> dict[str, Any]:
        """执行目录扫描

        Args:
            url: 目标 URL
            enable_bypass: 是否启用 403 绕过
            enable_jsfind: 是否启用 JS 查找
            enable_fingerprint: 是否启用指纹识别
            threads: 线程数
            timeout: 超时时间（秒）
            extensions: 文件扩展名，如 php,asp,aspx,jsp
            wordlist: 自定义字典路径
            max_recursion_depth: 最大递归深度
            user_agent: 自定义 User-Agent
            headers: 自定义请求头（JSON 格式）
            proxy: 代理地址，如 http://127.0.0.1:8080
        """
        if not DIRSEARCH_PY.exists():
            return {
                "success": False,
                "error": f"未找到 dirsearch.py: {DIRSEARCH_PY}",
            }

        # 构建命令
        cmd = [sys.executable, str(DIRSEARCH_PY), "-u", url]

        # 添加参数
        if enable_bypass:
            cmd.extend(["-b", "yes"])
        if enable_jsfind:
            cmd.extend(["-j", "yes"])
        if enable_fingerprint:
            cmd.extend(["-z", "yes"])

        cmd.extend(["-t", str(threads)])
        cmd.extend(["--timeout", str(timeout)])

        if extensions:
            cmd.extend(["-e", extensions])
        if wordlist:
            cmd.extend(["-w", wordlist])
        if max_recursion_depth > 0:
            cmd.extend(["-r", str(max_recursion_depth)])
        if user_agent:
            cmd.extend(["--user-agent", user_agent])
        if headers:
            cmd.extend(["-H", headers])
        if proxy:
            cmd.extend(["--proxy", proxy])

        # 不指定 format，使用默认输出（JSON 模式会导致进程卡住）

        try:
            # 用线程池执行，避免阻塞 FastMCP 事件循环
            result = await asyncio.to_thread(
                subprocess.run,
                cmd,
                cwd=str(TOOL_DIR),
                capture_output=True,
                text=True,
                timeout=300,  # 5分钟超时
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )

            # 解析输出
            output_lines = result.stdout.split('\n')
            error_lines = result.stderr.split('\n')

            # 查找生成的报告文件
            report_files = list(REPORTS_DIR.glob("*.json")) if REPORTS_DIR.exists() else []
            latest_report = None
            if report_files:
                latest_report = max(report_files, key=lambda p: p.stat().st_mtime)

            # 提取发现的路径
            discovered_paths = []
            status_codes = {}

            for line in output_lines:
                # 解析状态码信息
                if "Status:" in line:
                    match = re.search(r'Status:\s*(\d+)', line)
                    if match:
                        status_code = match.group(1)
                        if status_code not in status_codes:
                            status_codes[status_code] = 0
                        status_codes[status_code] += 1

                # 解析发现的路径
                if "[+]" in line and ("http://" in line or "https://" in line):
                    match = re.search(r'https?://[^\s]+', line)
                    if match:
                        discovered_paths.append(match.group(0))

            return {
                "success": True,
                "url": url,
                "command": " ".join(cmd),
                "discovered_paths": discovered_paths,
                "status_codes": status_codes,
                "report_file": str(latest_report) if latest_report else None,
                "stdout": output_lines[-50:] if len(output_lines) > 50 else output_lines,
                "stderr": error_lines[-20:] if len(error_lines) > 20 else error_lines,
                "exit_code": result.returncode,
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "扫描超时（5分钟）",
                "url": url,
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"执行异常：{str(e)}",
                "url": url,
            }

    @staticmethod
    async def bypass_403_single(url: str, path: str) -> dict[str, Any]:
        """对单个路径进行 403 绕过

        Args:
            url: 目标 URL
            path: 要绕过的路径，如 /admin
        """
        if not SINGLE_403PASS_PY.exists():
            return {
                "success": False,
                "error": f"未找到 single_403pass.py: {SINGLE_403PASS_PY}",
            }

        cmd = [sys.executable, str(SINGLE_403PASS_PY), "-u", url, "-p", path]

        try:
            result = await asyncio.to_thread(
                subprocess.run,
                cmd,
                cwd=str(TOOL_DIR),
                capture_output=True,
                text=True,
                timeout=60,  # 1分钟超时
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )

            # 解析输出
            bypassed_urls = []
            for line in result.stdout.split('\n'):
                if "http://" in line or "https://" in line:
                    match = re.search(r'https?://[^\s]+', line)
                    if match:
                        bypassed_urls.append(match.group(0))

            return {
                "success": True,
                "url": url,
                "path": path,
                "bypassed_urls": bypassed_urls,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "exit_code": result.returncode,
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "403 绕过超时（1分钟）",
                "url": url,
                "path": path,
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"执行异常：{str(e)}",
                "url": url,
                "path": path,
            }


# ============================================================
# 结果格式化
# ============================================================


def format_scan_result(result: dict) -> str:
    """格式化扫描结果"""
    if not result.get("success"):
        return f"扫描失败：{result.get('error', '未知错误')}"

    output = f"目录扫描结果\n"
    output += f"目标：{result.get('url')}\n"
    output += "=" * 60 + "\n\n"

    # 状态码统计
    status_codes = result.get("status_codes", {})
    if status_codes:
        output += "状态码统计：\n"
        for code, count in sorted(status_codes.items()):
            output += f"  {code}: {count}\n"
        output += "\n"

    # 发现的路径
    paths = result.get("discovered_paths", [])
    if paths:
        output += f"发现的路径（共 {len(paths)} 个）：\n"
        for i, path in enumerate(paths[:50], 1):  # 最多显示50个
            output += f"  [{i}] {path}\n"
        if len(paths) > 50:
            output += f"  ... 还有 {len(paths) - 50} 个路径未显示\n"
        output += "\n"
    else:
        output += "未发现任何路径\n\n"

    # 报告文件
    report_file = result.get("report_file")
    if report_file:
        output += f"详细报告已保存至：{report_file}\n"

    return output


def format_bypass_result(result: dict) -> str:
    """格式化 403 绕过结果"""
    if not result.get("success"):
        return f"403 绕过失败：{result.get('error', '未知错误')}"

    output = f"403 绕过结果\n"
    output += f"目标：{result.get('url')}\n"
    output += f"路径：{result.get('path')}\n"
    output += "=" * 60 + "\n\n"

    bypassed_urls = result.get("bypassed_urls", [])
    if bypassed_urls:
        output += f"成功绕过的 URL（共 {len(bypassed_urls)} 个）：\n"
        for i, url in enumerate(bypassed_urls, 1):
            output += f"  [{i}] {url}\n"
    else:
        output += "未找到可绕过的方法\n"

    return output


# ============================================================
# MCP 工具定义
# ============================================================


@mcp.tool()
async def dir_scan(
    url: str,
    enable_bypass: bool = False,
    enable_jsfind: bool = False,
    enable_fingerprint: bool = False,
    threads: int = 10,
    timeout: int = 10,
    extensions: str = "",
    wordlist: str = "",
    max_recursion_depth: int = 0,
    user_agent: str = "",
    headers: str = "",
    proxy: str = "",
) -> str:
    """执行目录扫描

    Args:
        url: 目标 URL，如 http://example.com
        enable_bypass: 是否启用 403 绕过（默认 False）
        enable_jsfind: 是否启用 JS 查找（默认 False）
        enable_fingerprint: 是否启用指纹识别（默认 False）
        threads: 线程数（默认 10）
        timeout: 超时时间（秒，默认 10）
        extensions: 文件扩展名，如 php,asp,aspx,jsp（默认空）
        wordlist: 自定义字典路径（默认空，使用内置字典）
        max_recursion_depth: 最大递归深度（默认 0，不递归）
        user_agent: 自定义 User-Agent（默认空）
        headers: 自定义请求头（JSON 格式字符串，默认空）
        proxy: 代理地址，如 http://127.0.0.1:8080（默认空）
    """
    result = await DirsearchEngine.run_dirsearch(
        url=url,
        enable_bypass=enable_bypass,
        enable_jsfind=enable_jsfind,
        enable_fingerprint=enable_fingerprint,
        threads=threads,
        timeout=timeout,
        extensions=extensions if extensions else None,
        wordlist=wordlist if wordlist else None,
        max_recursion_depth=max_recursion_depth,
        user_agent=user_agent if user_agent else None,
        headers=headers if headers else None,
        proxy=proxy if proxy else None,
    )

    return format_scan_result(result)


@mcp.tool()
async def bypass_403(
    url: str,
    path: str,
) -> str:
    """对单个路径进行 403 绕过

    Args:
        url: 目标 URL，如 http://example.com
        path: 要绕过的路径，如 /admin、/api、/config
    """
    result = await DirsearchEngine.bypass_403_single(url, path)
    return format_bypass_result(result)


@mcp.tool()
async def dir_scan_with_bypass(
    url: str,
    threads: int = 10,
    timeout: int = 10,
    extensions: str = "",
    wordlist: str = "",
) -> str:
    """执行目录扫描并自动对 403 路径进行绕过

    Args:
        url: 目标 URL，如 http://example.com
        threads: 线程数（默认 10）
        timeout: 超时时间（秒，默认 10）
        extensions: 文件扩展名，如 php,asp,aspx,jsp（默认空）
        wordlist: 自定义字典路径（默认空，使用内置字典）
    """
    # 先执行扫描
    scan_result = await DirsearchEngine.run_dirsearch(
        url=url,
        enable_bypass=True,  # 启用 403 绕过
        threads=threads,
        timeout=timeout,
        extensions=extensions if extensions else None,
        wordlist=wordlist if wordlist else None,
    )

    if not scan_result.get("success"):
        return format_scan_result(scan_result)

    # 提取 403 路径
    paths = scan_result.get("discovered_paths", [])
    output = format_scan_result(scan_result)
    output += "\n" + "=" * 60 + "\n"
    output += "403 绕过详情：\n\n"

    # 对每个 403 路径尝试绕过
    for path in paths:
        if "/403" in path or "403" in path:  # 简单判断
            path_only = path.split(url)[1] if url in path else path
            bypass_result = await DirsearchEngine.bypass_403_single(url, path_only)
            output += format_bypass_result(bypass_result) + "\n"

    return output


@mcp.tool()
async def get_available_wordlists() -> str:
    """获取可用的字典列表"""
    db_dir = TOOL_DIR / "db"

    if not db_dir.exists():
        return "字典目录不存在"

    wordlists = []
    for file in db_dir.glob("*.txt"):
        wordlists.append({
            "name": file.name,
            "path": str(file),
            "size": f"{file.stat().st_size} bytes",
        })

    if not wordlists:
        return "未找到字典文件"

    output = f"可用字典列表（共 {len(wordlists)} 个）：\n"
    output += "=" * 60 + "\n\n"

    for i, wl in enumerate(wordlists, 1):
        output += f"[{i}] {wl['name']}\n"
        output += f"    路径：{wl['path']}\n"
        output += f"    大小：{wl['size']}\n"
        output += "\n"

    return output


@mcp.tool()
async def check_dirsearch_status() -> str:
    """检查 Dirsearch 工具状态"""
    lines = ["Dirsearch 工具状态\n"]
    lines.append("=" * 50)

    # 检查主文件
    if DIRSEARCH_PY.exists():
        lines.append(f"  dirsearch.py：存在")
    else:
        lines.append(f"  dirsearch.py：不存在")

    # 检查 403 绕过工具
    if SINGLE_403PASS_PY.exists():
        lines.append(f"  single_403pass.py：存在")
    else:
        lines.append(f"  single_403pass.py：不存在")

    # 检查报告目录
    if REPORTS_DIR.exists():
        lines.append(f"  reports 目录：存在")
        report_count = len(list(REPORTS_DIR.glob("*.json")))
        lines.append(f"  历史报告数量：{report_count}")
    else:
        lines.append(f"  reports 目录：不存在")

    # 检查字典目录
    db_dir = TOOL_DIR / "db"
    if db_dir.exists():
        wordlist_count = len(list(db_dir.glob("*.txt")))
        lines.append(f"  字典数量：{wordlist_count}")
    else:
        lines.append(f"  db 目录：不存在")

    lines.append("\n  支持功能：")
    lines.append("    - dir_scan：执行目录扫描")
    lines.append("    - bypass_403：对单个路径进行 403 绕过")
    lines.append("    - dir_scan_with_bypass：扫描并自动绕过 403")
    lines.append("    - get_available_wordlists：获取可用字典列表")
    lines.append("    - check_dirsearch_status：检查工具状态")

    return "\n".join(lines)


# ============================================================
# 启动
# ============================================================

if __name__ == "__main__":
    print("Dirsearch MCP Server 启动中...")
    print(f"工作目录：{TOOL_DIR}")
    print()

    # 检查依赖
    if not DIRSEARCH_PY.exists():
        print(f"[ERROR] 未找到 dirsearch.py: {DIRSEARCH_PY}")
        sys.exit(1)

    print(f"dirsearch.py：{DIRSEARCH_PY}")
    print(f"single_403pass.py：{SINGLE_403PASS_PY}")
    print(f"reports 目录：{REPORTS_DIR}")
    print()

    print("启动 MCP 服务器（stdio 模式）...")
    print()

    mcp.run(transport="stdio")