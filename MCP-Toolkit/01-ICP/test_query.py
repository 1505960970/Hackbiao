import httpx

r = httpx.get("http://127.0.0.1:16181/query/web", params={"search": "mku.edu.cn", "pageSize": 10}, timeout=60)
d = r.json()
items = d.get("params", {}).get("list", [])
total = d.get("params", {}).get("total", 0)
print(f"共 {total} 条")
for i in items:
    print(f"  单位：{i.get('unitName')}")
    print(f"  域名：{i.get('domain')}")
    print(f"  主体备案号：{i.get('mainLicence')}")
    print(f"  网站备案号：{i.get('serviceLicence')}")
    print(f"  主办性质：{i.get('natureName')}")
    print(f"  审核时间：{i.get('updateRecordTime')}")
    print()
