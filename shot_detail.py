from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.goto("file:///home/user/Doubao/chats/38439444654576130/尾数版逐期命中.html")
    pg.wait_for_timeout(800)
    print("sw",pg.evaluate("document.documentElement.scrollWidth"),"rows",pg.evaluate("document.querySelectorAll('.row').length"))
    pg.screenshot(path="_dt1.png")
    pg.evaluate("window.scrollTo(0,700)"); pg.wait_for_timeout(300)
    pg.screenshot(path="_dt2.png")
    # 测筛选
    pg.click(".btn[data-f='n']"); pg.wait_for_timeout(300)
    vis=pg.evaluate("Array.from(document.querySelectorAll('.row')).filter(r=>r.style.display!=='none').length")
    print("只看未中",vis)
    b.close()
