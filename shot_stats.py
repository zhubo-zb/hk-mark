from playwright.sync_api import sync_playwright
import pathlib, os
os.environ.setdefault('PLAYWRIGHT_BINDIR','/usr/local/bin')
p=pathlib.Path('数字模型六肖统计.html').resolve().as_uri()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/local/bin/chromium', args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2)
    pg.goto(p); pg.wait_for_timeout(1200)
    print('scrollWidth', pg.evaluate('document.documentElement.scrollWidth'),
          'height', pg.evaluate('document.documentElement.scrollHeight'))
    print('info', pg.inner_text('#info'))
    pg.screenshot(path='_s1.png', full_page=True)
    pg.screenshot(path='_s_top.png')
    pg.click('.tab[data-f="miss"]'); pg.wait_for_timeout(300)
    print('miss info', pg.inner_text('#info'))
    pg.screenshot(path='_s_miss.png')
    b.close()
