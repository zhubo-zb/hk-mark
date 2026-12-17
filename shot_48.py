from playwright.sync_api import sync_playwright
import pathlib

f = pathlib.Path("2200期红线.html").resolve().as_uri()
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/local/bin/chromium", args=["--no-sandbox"])
    pg = br.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg.goto(f)
    pg.wait_for_timeout(600)
    w = pg.evaluate("document.documentElement.scrollWidth")
    h = pg.evaluate("document.body.scrollHeight")
    print("scrollWidth", w, "height", h)
    ys = [0, 700, 1400, 2100, 2800]
    for i, y in enumerate(ys, start=1):
        if y >= h:
            break
        hh = min(844, h - y)
        pg.screenshot(path="_y" + str(i) + ".png", full_page=True,
                      clip={"x": 0, "y": y, "width": 390, "height": hh})
        print("shot", i, y, hh)
    br.close()
