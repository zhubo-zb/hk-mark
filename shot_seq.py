from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.goto("file:///home/user/Doubao/chats/38439444654576130/连错与间隔.html")
    pg.wait_for_timeout(500)
    print("sw",pg.evaluate("document.documentElement.scrollWidth"),"h",pg.evaluate("document.body.scrollHeight"))
    pg.screenshot(path="_sq1.png")
    pg.evaluate("window.scrollTo(0,820)"); pg.wait_for_timeout(200)
    pg.screenshot(path="_sq2.png")
    pg.evaluate("window.scrollTo(0,1700)"); pg.wait_for_timeout(200)
    pg.screenshot(path="_sq3.png")
    b.close()
