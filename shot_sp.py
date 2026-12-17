from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.goto("file:///home/user/Doubao/chats/38439444654576130/跨度大小检验.html")
    pg.wait_for_timeout(400)
    print("sw",pg.evaluate("document.documentElement.scrollWidth"),"h",pg.evaluate("document.body.scrollHeight"))
    for i,y in enumerate([0,780,1560,2340,3120]):
        pg.evaluate("window.scrollTo(0,"+str(y)+")"); pg.wait_for_timeout(200)
        pg.screenshot(path="_sp%d.png"%(i+1))
    b.close()
