import httpx, base64, json

# Try multiple queries
queries = [
    'domain="mail.xmaj.com"',
    'host="mail.xmaj.com"',
    'cert="xmaj.com"',
    'domain="xmaj.com"',
    'host="xmaj.com"',
    'mail.xmaj.com',
]

for q in queries:
    qb64 = base64.b64encode(q.encode()).decode()
    r = httpx.get('https://fofoapi.com/api/v1/search/all', 
        params={'key':'plqo4oiqmpccu3bw85uc6d162w3qerd8', 'qbase64':qb64, 'size':50, 'page':1},
        verify=False, timeout=30)
    data = r.json()
    count = len(data.get('results', []))
    print(f"Query: {q} -> Results: {count}, Error: {data.get('error')}")
    if count > 0:
        for row in data.get('results', [])[:10]:
            print(f"  {json.dumps(row, ensure_ascii=False)}")
