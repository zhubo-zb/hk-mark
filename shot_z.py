from playwright.sync_api import sync_playwright
import pathlib
p = pathlib.Path('六肖_38码机制.html').resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/local/bin/chromium", args=["--no-sandbox"])
    pg = b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
    pg.goto(p); pg.wait_for_timeout(900)
    print('scrollWidth', pg.evaluate("document.documentElement.scrollWidth"),
          'height', pg.evaluate("document.documentElement.scrollHeight"))
    print('info', pg.eval_on_selector('#info','e=>e.textContent'))
    pg.screenshot(path='_z_top.png')
    pg.evaluate("document.getElementById('next').click()")
    pg.evaluate("document.getElementById('next').click()")
    pg.wait_for_timeout(300); print('after2', pg.eval_on_selector('#info','e=>e.textContent'))
    pg.screenshot(path='_z_list.png')
    # 滚到明细首屏（最新一期）
    pg.evaluate("document.querySelectorAll('.pr')[0].scrollIntoView({block:'start'})")
    pg.wait_for_timeout(300); pg.screenshot(path='_z_latest.png')
    pg.evaluate("window.scrollTo(0,0)")
    pg.evaluate("document.querySelector('.sr')?0:0")
    b.close()
