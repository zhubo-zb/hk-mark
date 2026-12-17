import json, urllib.request, ssl, time
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA = {"User-Agent":"Mozilla/5.0"}
base = "https://cdnravac.99900cc.app:5222/api/record/list?lotteryType=2&pageNum={}&pageSize=500"
all_rows=[]; total=None; page=1
while True:
    req = urllib.request.Request(base.format(page), headers=UA)
    d = json.loads(urllib.request.urlopen(req, timeout=40, context=ctx).read().decode("utf-8"))
    total = d.get("total")
    rows = d.get("rows") or []
    if not rows: break
    all_rows.extend(rows)
    print(f"page {page} got {len(rows)} cum {len(all_rows)}/{total}")
    if len(all_rows) >= (total or 0): break
    page += 1
    time.sleep(0.3)
json.dump(all_rows, open("ao_all.json","w"), ensure_ascii=False)
print("saved", len(all_rows))
