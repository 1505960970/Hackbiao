"""FOFA 搜索 mku.edu.cn"""
import httpx, base64

email = "test@test.com"
key = "plqo4oiqmpccu3bw85uc6d162w3qerd8"
base = "https://fofoapi.com/api/v1"
fields = "host,ip,port,title,domain,protocol,country,city,server"

queries = [
    ("域名搜索", 'domain="mku.edu.cn"'),
    ("证书搜索", 'cert="mku.edu.cn"'),
    ("标题搜索", 'title="mku"'),
    ("主IP搜索", 'ip="222.77.83.237"'),
    ("C段搜索", 'ip="222.77.83.0/24"'),
]

for label, q in queries:
    qb64 = base64.b64encode(q.encode()).decode()
    r = httpx.get(f"{base}/search/all", params={
        "email": email, "key": key, "qbase64": qb64,
        "size": 20, "fields": fields
    }, timeout=30)
    d = r.json()
    print(f"{'='*60}")
    print(f"[{label}] {q}")
    print(f"总数: {d.get('total', 'N/A')}")
    results = d.get("results", [])
    if not results:
        print("  无结果")
        continue
    print(f"\n结果列表 (共 {len(results)} 条):")
    print("-" * 60)
    for i, item in enumerate(results[:15], 1):
        if isinstance(item, list):
            h = item[0] if len(item) > 0 else ""
            ip = item[1] if len(item) > 1 else ""
            port = item[2] if len(item) > 2 else ""
            title = item[3] if len(item) > 3 else ""
            domain = item[4] if len(item) > 4 else ""
            protocol = item[5] if len(item) > 5 else ""
            country = item[6] if len(item) > 6 else ""
            city = item[7] if len(item) > 7 else ""
            server = item[8] if len(item) > 8 else ""
            print(f"  [{i}] {h}")
            print(f"      IP={ip}  Port={port}  Protocol={protocol}")
            print(f"      Title={title}")
            print(f"      Domain={domain}  Country={country}  City={city}")
            print(f"      Server={server}")
        else:
            print(f"  [{i}] {item}")
    print()

print(f"{'='*60}")
print("搜索完成")
