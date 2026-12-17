import asyncio,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox"])
        pg=await b.new_page()
        urls=[]
        pg.on("request",lambda r: urls.append(r.url) if "/api/" in r.url else None)
        await pg.goto("https://49tcc.com/",timeout=45000,wait_until="domcontentloaded")
        await pg.wait_for_timeout(4000)
        for t in ["开奖记录","开奖"]:
            try:
                el=pg.get_by_text(t,exact=False).first
                if await el.count(): await el.click(timeout=4000); break
            except Exception as e: print("click",t,e)
        await pg.wait_for_timeout(4000)
        for u in dict.fromkeys(urls):
            if "draw-state" in u or "media" in u or "friend" in u or "banner" in u or "notice" in u or "categor" in u or "gallery" in u: continue
            print(u)
        await b.close()
asyncio.run(main())
