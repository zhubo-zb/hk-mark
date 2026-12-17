from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.goto("file:///home/user/Doubao/chats/38439444654576130/连错熔断2期.html")
    pg.wait_for_timeout(500)
    pg.evaluate("document.getElementById('list').scrollIntoView()")
    pg.wait_for_timeout(300)
    pg.screenshot(path="_b_list.png")
    # 点熔断筛选
    pg.click("button[data-f='fz']"); pg.wait_for_timeout(300)
    print("熔断项", pg.evaluate("document.querySelectorAll('.pr.fz').length"))
    pg.screenshot(path="_b_fz.png")
    b.close()
