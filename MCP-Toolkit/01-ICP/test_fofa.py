import httpx, base64, asyncio

API_KEY = "8213751ffbf0b983d473b628e9262b1e"
API_URL = "https://fafaapi.ccwu.cc:8443/api/v1/search/all"
q = base64.b64encode('protocol=="socks5" && country=="CN"'.encode()).decode()

async def test():
    async with httpx.AsyncClient(verify=False) as c:
        r = await c.get(API_URL, params={"key": API_KEY, "qbase64": q, "size": 3, "page": 1}, timeout=15)
        d = r.json()
        print("Fields:", d.get("fields", []))
        print("Results:")
        for row in d.get("results", [])[:3]:
            print(row)

asyncio.run(test())
