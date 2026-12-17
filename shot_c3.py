from playwright.sync_api import sync_playwright
import pathlib
p=pathlib.Path("三肖逐期命中.html").resolve().as_uri()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.goto(p); pg.wait_for_timeout(1200)
    print("scrollWidth",pg.evaluate("document.documentElement.scrollWidth"))
    print("bodyW",pg.evaluate("document.body.scrollWidth"))
    print("rows",pg.evaluate("document.querySelectorAll('.rw').length"))
    pg.screenshot(path="_c3_top.png")
    pg.evaluate("window.scrollTo(0,1500)"); pg.wait_for_timeout(400); pg.screenshot(path="_c3_mid.png")
    pg.evaluate("window.scrollTo(0,3600)"); pg.wait_for_timeout(400); pg.screenshot(path="_c3_det.png")
    b.close()
