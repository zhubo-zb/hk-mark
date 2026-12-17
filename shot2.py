from playwright.sync_api import sync_playwright
import pathlib, sys
target = sys.argv[1]; prefix = sys.argv[2]
p = pathlib.Path(target).resolve()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/local/bin/chromium", args=["--no-sandbox"])
    for name,(w,h) in {"mob":(390,844),"desk":(1280,900)}.items():
        pg = b.new_page(viewport={"width":w,"height":h}, device_scale_factor=2)
        errs=[]; pg.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(p.as_uri()); pg.wait_for_timeout(800)
        info = pg.evaluate("""() => ({
          sw: document.documentElement.scrollWidth,
          cw: document.documentElement.clientWidth,
          cells: document.querySelectorAll('.cell').length,
          tabs: document.querySelectorAll('.tab').length,
          rate: (document.getElementById('rate')||{}).textContent||'',
          line: (document.getElementById('line')||document.getElementById('hitline')||{}).textContent||'',
          note: (document.getElementById('note')||{}).textContent||''
        })""")
        print(name, info, "溢出!" if info["sw"]>info["cw"]+1 else "无溢出", "JS错误:"+str(errs) if errs else "无JS错误")
        pg.screenshot(path=f"{prefix}_{name}_top.png")
        pg.close()
    b.close()
