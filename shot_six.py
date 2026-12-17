from playwright.sync_api import sync_playwright
import pathlib

f = pathlib.Path("六肖336.html").resolve().as_uri()
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/local/bin/chromium", args=["--no-sandbox"])
    pg = br.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg.goto(f)
    pg.wait_for_timeout(500)
    w = pg.evaluate("document.documentElement.scrollWidth")
    h = pg.evaluate("document.body.scrollHeight")
    print("scrollWidth", w, "height", h)
    pg.screenshot(path="_s1.png", full_page=True, clip={"x": 0, "y": 0, "width": 390, "height": min(844, h)})
    if h > 844:
        pg.screenshot(path="_s2.png", full_page=True,
                      clip={"x": 0, "y": 800, "width": 390, "height": min(844, h - 800)})
    br.close()
