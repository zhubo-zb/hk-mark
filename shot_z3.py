from playwright.sync_api import sync_playwright
import pathlib
p = pathlib.Path('六肖_38码机制.html').resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/local/bin/chromium", args=["--no-sandbox"])
    pg = b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
    pg.goto(p); pg.wait_for_timeout(800)
    for i,y in enumerate([880, 1180, 2700]):
        pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(200)
        pg.screenshot(path=f'_y_{i}.png')
    b.close()
