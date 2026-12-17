# -*- coding: utf-8 -*-
"""信息源探测：找可公开访问的「特码赔率 / 投注量」接口。
只做只读 GET，不登录、不下注、不改任何本地数据。
输出：每个候选 URL 的 HTTP 状态、内容类型、长度、片段。
"""
import subprocess
import json

UA = 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36'

CAND = [
    # 已确认可用的开奖源（对照组）
    'https://cdnravac.99900cc.app:5222/api/record/list?lotteryType=2&pageSize=3&pageNum=1',
    # 同域下猜测的赔率/盘口相关端点
    'https://cdnravac.99900cc.app:5222/api/',
    'https://cdnravac.99900cc.app:5222/api/odds/list?lotteryType=2',
    'https://cdnravac.99900cc.app:5222/api/lottery/odds?lotteryType=2',
    'https://cdnravac.99900cc.app:5222/api/record/odds?lotteryType=2',
    'https://cdnravac.99900cc.app:5222/api/config',
    'https://cdnravac.99900cc.app:5222/api/index',
    # 站点主域
    'https://99900.cc/',
    'https://www.99900.cc/',
    # 常见开奖/赔率站
    'https://www.macaumarksix.com/',
    'https://www.xg34.com/',
    'https://jincaiaomen.com/',
]


def probe(url):
    p = subprocess.run(
        ['curl', '-k', '-L', '-s', '-m', '18', '-A', UA,
         '-o', '/tmp/probe_body', '-w', '%{http_code} %{content_type} %{size_download}',
         url],
        capture_output=True, text=True)
    meta = (p.stdout or '').strip()
    body = ''
    try:
        body = open('/tmp/probe_body', encoding='utf-8', errors='replace').read()
    except Exception:
        pass
    return meta, body


for u in CAND:
    meta, body = probe(u)
    head = body[:120].replace('\n', ' ').strip()
    print('=' * 70)
    print('URL :', u)
    print('HTTP:', meta)
    print('HEAD:', head[:110])
    low = body.lower()
    if any(k in low for k in ('odds', '赔率', '倍', 'rate')):
        words = ['odds', '赔率', 'rate']
        for w in words:
            i = low.find(w)
            if i >= 0:
                print('  HIT[%s]: %s' % (w, body[max(0, i - 40):i + 80].replace('\n', ' ')))
