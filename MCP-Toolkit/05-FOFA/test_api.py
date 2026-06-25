"""FOFA 代理 API 测试脚本"""
import httpx
import base64
import json

# 配置
email = "test@test.com"
api_key = "plqo4oiqmpccu3bw85uc6d162w3qerd8"
base_url = "https://fofoapi.com/api/v1"

print("=" * 60)
print("FOFA 代理 API 测试")
print(f"Base URL: {base_url}")
print(f"API Key: {api_key[:8]}...")
print("=" * 60)

# 测试 1: 用户信息
print("\n[1] 测试用户信息接口...")
try:
    params = {"email": email, "key": api_key}
    resp = httpx.get(f"{base_url}/info/my", params=params, timeout=30)
    print(f"状态码: {resp.status_code}")
    data = resp.json()
    print(json.dumps(data, indent=2, ensure_ascii=False))
except Exception as e:
    print(f"错误: {e}")

# 测试 2: 搜索
print("\n[2] 测试搜索接口...")
try:
    query = 'domain="baidu.com"'
    qbase64 = base64.b64encode(query.encode("utf-8")).decode("utf-8")
    params = {
        "email": email,
        "key": api_key,
        "qbase64": qbase64,
        "size": 5,
    }
    resp = httpx.get(f"{base_url}/search/all", params=params, timeout=30)
    print(f"状态码: {resp.status_code}")
    data = resp.json()
    # 只显示摘要
    if isinstance(data, dict):
        for k, v in data.items():
            if k == "results":
                print(f"  {k}: [{len(v)} 条结果]")
            else:
                print(f"  {k}: {v}")
    else:
        print(str(data)[:500])
except Exception as e:
    print(f"错误: {e}")

# 测试 3: 统计数量
print("\n[3] 测试统计接口...")
try:
    query = 'domain="baidu.com"'
    qbase64 = base64.b64encode(query.encode("utf-8")).decode("utf-8")
    params = {
        "email": email,
        "key": api_key,
        "qbase64": qbase64,
        "size": 0,
    }
    resp = httpx.get(f"{base_url}/search/all", params=params, timeout=30)
    print(f"状态码: {resp.status_code}")
    data = resp.json()
    print(f"  总数: {data.get('total', 'N/A')}")
except Exception as e:
    print(f"错误: {e}")

print("\n" + "=" * 60)
print("测试完成")
