from playwright.sync_api import sync_playwright
import pathlib
p = pathlib.Path('六肖_38码机制.html').resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/local/bin/chromium", args=["--no-sandbox"])
    pg = b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
    pg.goto(p); pg.wait_for_timeout(800)
    for i,y in enumerate([1650, 2400, 3300, 4100]):
        pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(200)
        pg.screenshot(path=f'_z_{i}.png')
    b.close()
