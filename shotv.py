from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.goto("file:///home/user/Doubao/chats/38439444654576130/九肖杀肖投票.html")
    pg.wait_for_timeout(600)
    print("scrollWidth",pg.evaluate("document.documentElement.scrollWidth"))
    pg.screenshot(path="_v_top.png")
    pg.evaluate("window.scrollTo(0,900)"); pg.wait_for_timeout(250); pg.screenshot(path="_v_1.png")
    pg.evaluate("window.scrollTo(0,2200)"); pg.wait_for_timeout(250); pg.screenshot(path="_v_2.png")
    b.close()
