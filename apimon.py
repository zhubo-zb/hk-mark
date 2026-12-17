# -*- coding: utf-8 -*-
"""盯 369777 公开接口：看当期号码是在开奖前就写入，还是开奖后才出现。
记录 JSONL：抓取时刻 / 期号 / 日期 / draw_time / 号码 / updated_at / HTTP 头。
关键窗口（21:00-22:30）加密到 60 秒一次，其余 5 分钟一次。"""
import datetime
import json
import os
import time
import urllib.request

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'apimon.jsonl')
API = 'https://369777.cc/api/latest.json'
STOP = datetime.datetime(2026, 12, 17, 1, 0)


def now():
    return datetime.datetime.now()


def fetch():
    req = urllib.request.Request(API, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            body = r.read()
            hdr = {k: r.headers.get(k) for k in ('Last-Modified', 'ETag', 'Age', 'CF-Cache-Status')}
            code = r.status
    except Exception as e:
        return dict(code=-1, err=str(e)[:120])
    try:
        j = json.loads(body)
    except Exception:
        return dict(code=code, err='bad-json', size=len(body))
    m = j.get('macau', {})
    return dict(code=code, size=len(body), updated_at=j.get('updated_at'),
                issue=m.get('issue'), date=m.get('date'), draw_time=m.get('draw_time'),
                numbers=m.get('numbers'), special=m.get('special'), hdr=hdr)


def main():
    while now() < STOP:
        t = now()
        rec = dict(ts=t.isoformat(timespec='seconds'), **{k: v for k, v in fetch().items()})
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        h, mi = t.hour, t.minute
        in_win = (h == 21) or (h == 22 and mi <= 30)
        time.sleep(60 if in_win else 300)


if __name__ == '__main__':
    main()
