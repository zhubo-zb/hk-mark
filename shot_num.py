import asyncio
from playwright.async_api import async_playwright

F='file:///home/user/Doubao/chats/38439444654576130/数字模型六肖347.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/local/bin/chromium',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
        await pg.goto(F); await pg.wait_for_timeout(600)
        sw=await pg.evaluate("document.documentElement.scrollWidth")
        h=await pg.evaluate("document.body.scrollHeight")
        print('scrollWidth',sw,'height',h)
        await pg.screenshot(path='_x1.png',full_page=True)
        await pg.screenshot(path='_x_top.png')
        await b.close()
asyncio.run(main())
