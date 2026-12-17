from playwright.sync_api import sync_playwright
import pathlib
u=pathlib.Path("三个公式实测.html").resolve().as_uri()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.goto(u); pg.wait_for_timeout(900)
    print("sw",pg.evaluate("document.documentElement.scrollWidth"))
    pg.screenshot(path="_f3a.png")
    pg.evaluate("window.scrollTo(0,780)"); pg.wait_for_timeout(300); pg.screenshot(path="_f3b.png")
    pg.evaluate("window.scrollTo(0,1750)"); pg.wait_for_timeout(300); pg.screenshot(path="_f3c.png")
    b.close()
