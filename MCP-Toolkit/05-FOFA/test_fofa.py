import httpx
import base64

email = 'test@test.com'
key = 'plqo4oiqmpccu3bw85uc6d162w3qerd8'
base_url = 'https://fofoapi.com/api/v1'
query = 'domain="xmsei.cn"'
qbase64 = base64.b64encode(query.encode()).decode()

params = {
    'email': email,
    'key': key,
    'qbase64': qbase64,
    'size': 100,
    'fields': 'host,ip,port,title,domain,protocol,country,city,server'
}

r = httpx.get(f'{base_url}/search/all', params=params, timeout=30)
data = r.json()

if data.get('error'):
    print('错误:', data.get('errmsg'))
else:
    print(f'总数: {data.get("total", 0)}')
    print(f'返回: {data.get("size", 0)} 条')
    print()
    results = data.get('results', [])
    for i, row in enumerate(results[:25], 1):
        host = row[0] if len(row) > 0 else ''
        ip = row[1] if len(row) > 1 else ''
        port = row[2] if len(row) > 2 else ''
        title = row[3] if len(row) > 3 else ''
        domain = row[4] if len(row) > 4 else ''
        server = row[8] if len(row) > 8 else ''
        print(f'[{i}] {host} | {ip}:{port} | {title[:25] if title else ""} | {server[:15] if server else ""}')