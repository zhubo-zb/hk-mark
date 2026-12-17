import json, os, subprocess, sys, time, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
APP = 'app_17m1gv0xaj5'
APP_STAT = 'app_17m0ch5xssv'
PY = '/opt/python3.12/bin/python3'
LOG = os.path.join(ROOT, 'auto28.log')


def log(msg):
    line = '[%s] %s' % (datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), msg)
    print(line)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def sh(cmd, cwd=ROOT, timeout=600):
    r = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or ''), (r.stderr or '')


def main():
    os.chdir(ROOT)
    log('--- 开始 ---')

    # 1 拉最新开奖
    rc, out, err = sh('%s daily_update.py' % PY, timeout=180)
    tail = ' | '.join([x for x in (out.strip().splitlines()[-4:] if out.strip() else [])])
    log('抓取开奖 rc=%d %s %s' % (rc, tail, err.strip()[:120]))

    # 2 重算 28 码
    rc, out, err = sh('%s gen28_auto.py' % PY, timeout=900)
    if rc != 0:
        log('重算失败 rc=%d %s' % (rc, err.strip()[:400]))
        return 1
    lines = [x for x in out.strip().splitlines() if x.strip()]
    for x in lines[:4]:
        log('重算: ' + x)

    # 2b 重算 24 码 / 38 码档
    for _sc in ('gen24.py', 'gen38m.py'):
        _pre = 'DUMP=/tmp/dump38.json ' if _sc == 'gen38m.py' else ''
        rc, out, err = sh('%s%s %s' % (_pre, PY, _sc), timeout=900)
        if rc != 0:
            log('%s 失败 rc=%d %s' % (_sc, rc, err.strip()[:300]))
            return 1
        _l = [x for x in out.strip().splitlines() if '历史' in x]
        log('%s: %s' % (_sc, _l[0] if _l else 'ok'))

    # 2b2 尾池 / 7 尾 / 9 肖：这些档位以前不随流水线重算，页面会停在上一期
    _tail_steps = [
        ('28 尾池', 'OUT=m28_tail.json OUTR=/tmp/_t28r.json OUTR2=/tmp/_t28roll.json KQT=7 KZD=8 KFILL=0 %s gen28_sweep.py' % PY),
        ('24 尾池', 'OUT=m24_tail.json OUTR=/tmp/_t24r.json OUTR2=/tmp/_t24roll.json KQT=7 KFILL=0 %s gen24_sweep.py' % PY),
        ('7 尾层', '%s tail_export.py' % PY),
        ('尾历史', '%s tail_hist.py' % PY),
        ('9 肖', '%s refresh9x.py' % PY),
    ]
    for _nm, _cmd in _tail_steps:
        rc, out, err = sh(_cmd, timeout=900)
        if rc != 0:
            log('%s 失败 rc=%d %s' % (_nm, rc, err.strip()[:300]))
            return 1
        _l = [x for x in out.strip().splitlines() if x.strip()]
        log('%s: %s' % (_nm, _l[-1][:120] if _l else 'ok'))

    # 2b3 港彩三法逐期表：杀肖四条法的往期回放要用「当期对应那一期港彩」
    rc, out, err = sh('%s gen_hk_meth.py' % PY, timeout=300)
    log('港彩方法表 rc=%d %s' % (rc, (out or err).strip()[:160] if (out or err) else 'ok'))

    # 2c 生成并发布统计版（三档统计；失败不阻断主页面）
    rc, out, err = sh('%s stat3_gen.py' % PY, timeout=300)
    if rc != 0:
        log('统计版生成失败 rc=%d %s' % (rc, err.strip()[:300]))
    else:
        log('统计版: ' + out.strip()[:160])
        rc2, out2, err2 = sh('lark-cli apps +deploy --file-path ./三档统计版.html --app-id %s' % APP_STAT, timeout=300)
        try:
            j2 = json.loads(out2[out2.index('{'):])
            log('统计版发布 ok=%s release=%s' % (bool(j2.get('ok')), (j2.get('data') or {}).get('release_id', '')))
        except Exception:
            log('统计版发布返回无法解析 rc=%d %s' % (rc2, (out2 or err2).strip()[:200]))

    # 2d 发布存档（当天推出去的号码原样落盘，往期记录可追溯）
    rc, out, err = sh('%s snap_pub.py' % PY, timeout=60)
    if rc != 0:
        log('存档失败 rc=%d %s' % (rc, err.strip()[:200]))
    else:
        log(out.strip()[:120])

    # 3 拼进页面
    rc, out, err = sh('%s splice28.py' % PY, timeout=120)
    if rc != 0:
        log('拼页失败 %s' % err.strip()[:300])
        return 1
    log('拼页: ' + out.strip()[:120])

    # 4 发布
    rc, out, err = sh('lark-cli apps +deploy --file-path ./港彩澳彩预测.html --app-id %s' % APP, timeout=300)
    try:
        j = json.loads(out[out.index('{'):])
    except Exception:
        log('发布返回无法解析 rc=%d out=%s err=%s' % (rc, out[:200], err[:200]))
        return 1
    if not j.get('ok'):
        log('发布失败 %s' % json.dumps(j.get('error'), ensure_ascii=False)[:300])
        return 1
    rid = j['data'].get('release_id')
    if j['data'].get('online_url') and not rid:
        log('已同步完成 %s' % j['data']['online_url'])
        return 0
    log('发布受理 release=%s 轮询…' % rid)

    # 5 轮询到 finished
    for _ in range(40):
        time.sleep(6)
        rc, out, err = sh('lark-cli apps +release-get --app-id %s --release-id %s' % (APP, rid), timeout=120)
        try:
            k = json.loads(out[out.index('{'):])
        except Exception:
            continue
        st = (k.get('data') or {}).get('status')
        if st == 'finished':
            log('发布完成 %s' % (k['data'].get('online_url') or ''))
            return 0
        if st in ('failed', 'error'):
            log('发布失败 status=%s' % st)
            return 1
    log('轮询超时，发布仍未完成')
    return 1


if __name__ == '__main__':
    sys.exit(main())
