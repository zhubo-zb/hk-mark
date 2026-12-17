from playwright.sync_api import sync_playwright
import pathlib
p = pathlib.Path("六肖两期统计.html").resolve()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/local/bin/chromium", args=["--no-sandbox"])
    for name,(w,h) in {"mob":(390,844),"desk":(1280,900)}.items():
        pg = b.new_page(viewport={"width":w,"height":h}, device_scale_factor=2)
        pg.goto(p.as_uri())
        pg.wait_for_timeout(700)
        info = pg.evaluate("""() => ({
          sw: document.documentElement.scrollWidth,
          cw: document.documentElement.clientWidth,
          cells: document.querySelectorAll('.cell').length,
          tabs: document.querySelectorAll('.tab').length,
          rate: document.getElementById('rate').textContent,
          cur: document.getElementById('curstat').textContent,
          note: document.getElementById('note').textContent
        })""")
        print(name, info, "溢出" if info["sw"]>info["cw"]+1 else "无溢出")
        pg.screenshot(path=f"_{name}_top.png")
        pg.screenshot(path=f"_{name}_full.png", full_page=True)
        pg.close()
    b.close()
