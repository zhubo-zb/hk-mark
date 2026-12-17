from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.goto("file:///home/user/Doubao/chats/38439444654576130/全方法反向.html")
    pg.wait_for_timeout(400)
    print("sw",pg.evaluate("document.documentElement.scrollWidth"),"h",pg.evaluate("document.body.scrollHeight"))
    for i,y in enumerate([0,760,1520,2280,3040,3800,4560]):
        pg.evaluate("window.scrollTo(0,"+str(y)+")"); pg.wait_for_timeout(150)
        pg.screenshot(path="_u%d.png"%(i+1))
    b.close()
