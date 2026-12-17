from playwright.sync_api import sync_playwright
import pathlib
p = pathlib.Path('九肖对标38码.html').resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/local/bin/chromium", args=["--no-sandbox"])
    pg = b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
    pg.goto(p); pg.wait_for_timeout(900)
    print('scrollWidth', pg.evaluate("document.documentElement.scrollWidth"), 'h', pg.evaluate("document.documentElement.scrollHeight"))
    print('info', pg.eval_on_selector('#info','e=>e.textContent'))
    pg.screenshot(path='_n_top.png')
    for i,y in enumerate([900, 1700, 2400]):
        pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(200); pg.screenshot(path=f'_n_{i}.png')
    b.close()
