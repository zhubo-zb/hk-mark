import io, json, sys

p = 'auto28.py'
s = io.open(p, encoding='utf-8').read()

if 'APP_STAT' not in s:
    s = s.replace("APP = 'app_17m1gv0xaj5'", "APP = 'app_17m1gv0xaj5'\nAPP_STAT = 'app_17m0ch5xssv'", 1)

anchor = "    log('发布: ' + out.strip()[:200])"
if 'stat3_gen.py' not in s:
    add = anchor + """

    # 6 更新统计版（三档统计）
    rc, out, err = sh('%s stat3_gen.py' % PY, timeout=300)
    if rc != 0:
        log('统计版生成失败 rc=%d %s' % (rc, err.strip()[:300]))
        return 1
    log('统计版: ' + out.strip()[:160])
    rc, out, err = sh('lark-cli apps +deploy --file-path ./三档统计版.html --app-id %s' % APP_STAT, timeout=300)
    try:
        j = json.loads(out[out.index('{'):])
        rid = j.get('data', {}).get('release_id', '')
        ok = bool(j.get('ok'))
    except Exception:
        rid, ok = '', False
    log('统计版发布 ok=%s release=%s' % (ok, rid))
"""
    s = s.replace(anchor, add, 1)

io.open(p, 'w', encoding='utf-8').write(s)
print('patched', 'stat3_gen.py' in s, 'APP_STAT' in s)
