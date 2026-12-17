from playwright.sync_api import sync_playwright
import pathlib

f = pathlib.Path("六肖为什么只换一个.html").resolve().as_uri()
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/local/bin/chromium", args=["--no-sandbox"])
    pg = br.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg.goto(f)
    pg.wait_for_timeout(500)
    w = pg.evaluate("document.documentElement.scrollWidth")
    h = pg.evaluate("document.body.scrollHeight")
    print("scrollWidth", w, "height", h)
    for i in range(0, h, 800):
        pg.screenshot(path="_t%d.png" % (i // 800 + 1), full_page=True,
                      clip={"x": 0, "y": i, "width": 390, "height": min(800, h - i)})
    br.close()
