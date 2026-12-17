import json, os, subprocess, sys, time, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
APP = 'app_17m1gv0xaj5'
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
