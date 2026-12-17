# -*- coding: utf-8 -*-
"""每日更新：抓开奖 → 重算各档 → 拼页 → 生成 index.html（供 GitHub Pages 直接托管）"""
import os, sys, subprocess, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def sh(cmd, timeout=1200):
    r = subprocess.run(cmd, cwd=ROOT, shell=True, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or ''), (r.stderr or '')


def log(msg):
    print('[%s] %s' % (datetime.datetime.now().strftime('%H:%M:%S'), msg), flush=True)


CRITICAL = [
    ('抓开奖', '%s daily_update.py' % PY),
    ('28码', '%s gen28_auto.py' % PY),
    ('24码', '%s gen24.py' % PY),
    ('38码', 'DUMP=/tmp/dump38.json %s gen38m.py' % PY),
]

OPTIONAL = [
    ('28尾池', 'OUT=m28_tail.json OUTR=/tmp/_t28r.json OUTR2=/tmp/_t28roll.json KQT=7 KZD=8 KFILL=0 %s gen28_sweep.py' % PY),
    ('24尾池', 'OUT=m24_tail.json OUTR=/tmp/_t24r.json OUTR2=/tmp/_t24roll.json KQT=7 KFILL=0 %s gen24_sweep.py' % PY),
    ('7尾层', '%s tail_export.py' % PY),
    ('尾历史', '%s tail_hist.py' % PY),
    ('9肖', '%s refresh9x.py' % PY),
    ('港彩方法表', '%s gen_hk_meth.py' % PY),
    ('统计版', '%s stat3_gen.py' % PY),
    ('存档', '%s snap_pub.py' % PY),
]


def main():
    os.chdir(ROOT)
    for name, cmd in CRITICAL:
        rc, out, err = sh(cmd)
        last = ([x for x in out.strip().splitlines() if x.strip()] or [''])[-1][:150]
        log('%s rc=%d %s' % (name, rc, last))
        if rc != 0:
            log('关键步骤失败，终止：%s' % (err.strip()[:300] or out.strip()[:300]))
            return 1
    for name, cmd in OPTIONAL:
        rc, out, err = sh(cmd)
        last = ([x for x in out.strip().splitlines() if x.strip()] or [''])[-1][:150]
        log('%s rc=%d %s' % (name, rc, last))
        if rc != 0:
            log('（非关键步骤失败，继续）%s: %s' % (name, err.strip()[:200]))

    rc, out, err = sh('%s splice28.py' % PY, timeout=300)
    log('拼页 rc=%d %s' % (rc, (out.strip().splitlines() or [''])[-1][:150]))
    if rc != 0:
        log('拼页失败：%s' % err.strip()[:300])
        return 1

    rc, out, err = sh('%s lockpage.py' % PY, timeout=300)
    log('加密 rc=%d %s' % (rc, (out.strip().splitlines() or [''])[-1][:150]))
    if rc != 0:
        log('加密失败（多半是没配 PAGE_PASS 密码），为避免明文进仓库已终止：%s' % (err.strip()[:200] or 'no PAGE_PASS'))
        return 1

    # 明文一律不留、不进仓库
    for f in ('港彩澳彩预测.html', '三档统计版.html'):
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            os.remove(p)
    log('已生成加密 index.html %d 字节' % os.path.getsize(os.path.join(ROOT, 'index.html')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
