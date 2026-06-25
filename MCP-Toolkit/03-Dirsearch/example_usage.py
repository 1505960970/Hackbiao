#!/usr/bin/env python3
"""
Dirsearch MCP Server 使用示例
"""

import asyncio
import json
from pathlib import Path

# 假设 MCP 服务器已启动，这里演示如何调用工具


async def example_usage():
    """演示如何使用 Dirsearch MCP 工具"""

    print("=" * 60)
    print("Dirsearch MCP Server 使用示例")
    print("=" * 60)
    print()

    # 示例 1：基础目录扫描
    print("[示例 1] 基础目录扫描")
    print("-" * 60)
    print("调用：dir_scan(url='http://example.com')")
    print()
    print("预期输出：")
    print("  目录扫描结果")
    print("  目标：http://example.com")
    print("  ============================================================\n")
    print("  状态码统计：")
    print("    200: 5")
    print("    403: 2")
    print("    404: 150\n")
    print("  发现的路径（共 5 个）：")
    print("    [1] http://example.com/admin")
    print("    [2] http://example.com/api")
    print("    [3] http://example.com/login.php")
    print("    [4] http://example.com/config.php")
    print("    [5] http://example.com/backup.zip")
    print()

    # 示例 2：启用 403 绕过
    print("[示例 2] 启用 403 绕过的目录扫描")
    print("-" * 60)
    print("调用：dir_scan(url='http://example.com', enable_bypass=True)")
    print()
    print("预期输出：")
    print("  目录扫描结果")
    print("  目标：http://example.com")
    print("  ============================================================\n")
    print("  发现的路径（共 5 个）：")
    print("    [1] http://example.com/admin (403)")
    print("    [2] http://example.com/api (403)")
    print("    ...\n")
    print("  403 绕过详情：")
    print("    成功绕过的 URL（共 1 个）：")
    print("      [1] http://example.com/admin/")
    print()

    # 示例 3：自定义扩展名和线程数
    print("[示例 3] 自定义扩展名和线程数")
    print("-" * 60)
    print("调用：dir_scan(url='http://example.com', extensions='php,asp', threads=20)")
    print()
    print("说明：")
    print("  - 只扫描 .php 和 .asp 文件")
    print("  - 使用 20 个线程加速扫描")
    print()

    # 示例 4：使用代理
    print("[示例 4] 使用代理扫描")
    print("-" * 60)
    print("调用：dir_scan(url='http://example.com', proxy='http://127.0.0.1:8080')")
    print()
    print("说明：")
    print("  - 通过本地代理 127.0.0.1:8080 进行扫描")
    print("  - 适合需要隐藏真实 IP 或绕过 WAF 的场景")
    print()

    # 示例 5：单个路径 403 绕过
    print("[示例 5] 对单个路径进行 403 绕过")
    print("-" * 60)
    print("调用：bypass_403(url='http://example.com', path='/admin')")
    print()
    print("预期输出：")
    print("  403 绕过结果")
    print("  目标：http://example.com")
    print("  路径：/admin")
    print("  ============================================================\n")
    print("  成功绕过的 URL（共 2 个）：")
    print("    [1] http://example.com/admin/")
    print("    [2] http://example.com/admin/index.php")
    print()

    # 示例 6：获取可用字典
    print("[示例 6] 获取可用字典列表")
    print("-" * 60)
    print("调用：get_available_wordlists()")
    print()
    print("预期输出：")
    print("  可用字典列表（共 6 个）：")
    print("  ============================================================\n")
    print("  [1] 400_blacklist.txt")
    print("      路径：C:\\...\\db\\400_blacklist.txt")
    print("      大小：1234 bytes\n")
    print("  [2] 403_blacklist.txt")
    print("      路径：C:\\...\\db\\403_blacklist.txt")
    print("      大小：5678 bytes\n")
    print("  ...")
    print()

    # 示例 7：使用自定义字典
    print("[示例 7] 使用自定义字典扫描")
    print("-" * 60)
    print("调用：dir_scan(url='http://example.com', wordlist='db/custom.txt')")
    print()
    print("说明：")
    print("  - 使用自定义字典 db/custom.txt 进行扫描")
    print("  - 适合针对特定目标的定制化扫描")
    print()

    # 示例 8：检查工具状态
    print("[示例 8] 检查工具状态")
    print("-" * 60)
    print("调用：check_dirsearch_status()")
    print()
    print("预期输出：")
    print("  Dirsearch 工具状态")
    print("  ===================================================\n")
    print("    dirsearch.py：存在")
    print("    single_403pass.py：存在")
    print("    reports 目录：存在")
    print("    历史报告数量：3")
    print("    字典数量：6\n")
    print("    支持功能：")
    print("      - dir_scan：执行目录扫描")
    print("      - bypass_403：对单个路径进行 403 绕过")
    print("      - dir_scan_with_bypass：扫描并自动绕过 403")
    print("      - get_available_wordlists：获取可用字典列表")
    print("      - check_dirsearch_status：检查工具状态")
    print()

    print("=" * 60)
    print("示例演示完成")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(example_usage())