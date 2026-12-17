from playwright.sync_api import sync_playwright
import pathlib
u=pathlib.Path("尾数版优化.html").resolve().as_uri()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.goto(u); pg.wait_for_timeout(800)
    print("sw",pg.evaluate("document.documentElement.scrollWidth"),"h",pg.evaluate("document.body.scrollHeight"))
    pg.screenshot(path="_to1.png"); pg.evaluate("window.scrollTo(0,720)"); pg.wait_for_timeout(250); pg.screenshot(path="_to2.png")
    b.close()
