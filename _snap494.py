import asyncio,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox","--disable-dev-shm-usage"])
        pg=await b.new_page()
        hits=[]
        async def on_resp(r):
            u=r.url
            if "/api/" in u:
                try:
                    j=await r.json()
                    hits.append((u,j))
                except Exception:
                    hits.append((u,None))
        pg.on("response",on_resp)
        try:
            await pg.goto("https://49tcc.com/",timeout=45000,wait_until="networkidle")
        except Exception as e:
            print("goto:",e)
        await pg.wait_for_timeout(4000)
        for u,j in hits:
            print("URL:",u)
            if j: print(json.dumps(j,ensure_ascii=False)[:1500])
        await b.close()
asyncio.run(main())
