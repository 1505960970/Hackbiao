"""
测试 Dirsearch MCP Server
"""

import asyncio
import sys
from pathlib import Path

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from dirsearch_mcp_server import DirsearchEngine


async def test_dirsearch():
    """测试 Dirsearch MCP 服务器"""

    print("=" * 60)
    print("Dirsearch MCP Server 测试")
    print("=" * 60)
    print()

    # 测试 1：检查工具状态
    print("[测试 1] 检查工具状态")
    print("-" * 60)

    if not Path("dirsearch.py").exists():
        print("❌ dirsearch.py 不存在")
        return False
    print("✅ dirsearch.py 存在")

    if not Path("single_403pass.py").exists():
        print("❌ single_403pass.py 不存在")
        return False
    print("✅ single_403pass.py 存在")

    reports_dir = Path("reports")
    if reports_dir.exists():
        report_count = len(list(reports_dir.glob("*.json")))
        print(f"✅ reports 目录存在，历史报告数量：{report_count}")
    else:
        print("⚠️  reports 目录不存在（首次运行会自动创建）")

    db_dir = Path("db")
    if db_dir.exists():
        wordlist_count = len(list(db_dir.glob("*.txt")))
        print(f"✅ db 目录存在，字典数量：{wordlist_count}")
    else:
        print("❌ db 目录不存在")
        return False

    print()

    # 测试 2：获取可用字典
    print("[测试 2] 获取可用字典")
    print("-" * 60)

    for i, wordlist in enumerate(sorted(db_dir.glob("*.txt")), 1):
        size = wordlist.stat().st_size
        print(f"  [{i}] {wordlist.name} ({size} bytes)")

    print()

    # 测试 3：模拟扫描（不实际执行）
    print("[测试 3] 模拟扫描命令构建")
    print("-" * 60)

    test_url = "http://example.com"
    result = DirsearchEngine.run_dirsearch(
        url=test_url,
        enable_bypass=True,
        enable_jsfind=False,
        enable_fingerprint=False,
        threads=10,
        timeout=10,
        extensions="php,asp",
    )

    if result.get("success"):
        print(f"✅ 命令构建成功")
        print(f"  URL: {result.get('url')}")
        print(f"  命令: {result.get('command')}")
    else:
        print(f"❌ 命令构建失败: {result.get('error')}")

    print()

    # 测试 4：模拟 403 绕过（不实际执行）
    print("[测试 4] 模拟 403 绕过命令构建")
    print("-" * 60)

    result = DirsearchEngine.bypass_403_single(
        url=test_url,
        path="/admin"
    )

    if result.get("success"):
        print(f"✅ 403 绕过命令构建成功")
        print(f"  URL: {result.get('url')}")
        print(f"  路径: {result.get('path')}")
    else:
        print(f"❌ 403 绕过命令构建失败: {result.get('error')}")

    print()
    print("=" * 60)
    print("测试完成")
    print("=" * 60)

    return True


if __name__ == "__main__":
    try:
        success = asyncio.run(test_dirsearch())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n测试已取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n测试失败：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)