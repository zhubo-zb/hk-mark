from playwright.sync_api import sync_playwright
import pathlib
u = pathlib.Path('38码池筛六肖.html').resolve().as_uri()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
    pg.goto(u); pg.wait_for_timeout(1000)
    print('scrollWidth', pg.evaluate('document.documentElement.scrollWidth'),
          'height', pg.evaluate('document.documentElement.scrollHeight'))
    print('info', pg.inner_text('#info'))
    pg.screenshot(path='_p_top.png')
    b.close()
