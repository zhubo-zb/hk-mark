from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.goto("file:///home/user/Doubao/chats/38439444654576130/连错归因阀值.html")
    pg.wait_for_timeout(600)
    print("scrollWidth",pg.evaluate("document.documentElement.scrollWidth"))
    pg.screenshot(path="_t_top.png")
    for i,y in enumerate([900,1900,2900,3900,4900,5900],1):
        pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(220)
        pg.screenshot(path=f"_t_{i}.png")
    b.close()
