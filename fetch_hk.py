import json, subprocess
rows=[]
page=1
while True:
    url=f"https://cdnravac.99900cc.app:5222/api/record/list?lotteryType=1&pageNum={page}&pageSize=500"
    out=subprocess.run(["curl","-s","-k","--max-time","40","-A","Mozilla/5.0",url],capture_output=True).stdout
    d=json.loads(out)
    r=d["rows"]
    if not r: break
    rows+=r
    print(f"page {page}: +{len(r)} total {len(rows)}/{d['total']}")
    if len(rows)>=d["total"]: break
    page+=1
json.dump(rows,open("hk_all.json","w"),ensure_ascii=False)
print("saved",len(rows))
