"""发布存档：把每一期"实际推出去"的号码原样落盘。

用途：往期记录争议时，可以按 (年,期号) 追到当天发布的那一屏，而不是事后回放。
文件：
  snapshots/pub_<date>_p<period>.json   —— 当次发布内容（可被同日重跑覆盖，内容相同）
  snapshots/pub_log.jsonl              —— 追加日志，每次发布一行
"""
import json, os, datetime

os.makedirs('snapshots', exist_ok=True)

d38 = json.load(open('m38_auto.json', encoding='utf-8'))
d28 = json.load(open('m28_auto.json', encoding='utf-8'))
d24 = json.load(open('m24_auto.json', encoding='utf-8'))
p9 = json.load(open('9x.json', encoding='utf-8'))
ao = json.load(open('ao_draws.json', encoding='utf-8'))

P = int(d38['meta']['pend_p'])
_nx = [r for r in ao if int(r['period']) == P and str(r.get('date', '')).startswith(
    str(datetime.datetime.now().year))]
draw_date = _nx[-1]['date'] if _nx else str(p9['next'].get('date') or '')

def pool(d, key=None):
    nx = d['next']
    k = str(P) if str(P) in nx else list(nx)[-1]
    return [int(x) for x in str(nx[k]).split()]

rec = {
    'stamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
    'period': P,
    'draw_date': draw_date,
    'm38': pool(d38),
    'm28': pool(d28),
    'm24': pool(d24),
    'm38_meta': {k: d38['meta'].get(k) for k in ('n', 'hit', 'rate', 'asof')},
    'm28_meta': {k: d28['meta'].get(k) for k in ('n', 'hit', 'rate', 'asof')},
    'm24_meta': {k: d24['meta'].get(k) for k in ('n', 'hit', 'rate', 'asof')},
    'nine': p9['next']['list'],
    'nine_meta': {k: p9['meta'].get(k) for k in ('n', 'hit', 'rate', 'asof')},
}
try:
    tp = json.load(open('tail_pick.json', encoding='utf-8'))
    rec['tails'] = tp['tails']
    rec['tails_kill'] = tp.get('kill')
    rec['tails_meta'] = {'n': tp.get('n'), 'rate': tp.get('rate')}
except FileNotFoundError:
    pass

fn = 'snapshots/pub_%s_p%d.json' % (datetime.date.today().isoformat(), P)
with open(fn, 'w', encoding='utf-8') as f:
    json.dump(rec, f, ensure_ascii=False, indent=1)
with open('snapshots/pub_log.jsonl', 'a', encoding='utf-8') as f:
    f.write(json.dumps(rec, ensure_ascii=False) + '\n')
print('存档: 第%d期(开奖日 %s) 38码%d 28码%d 24码%d 9肖%d 尾%s → %s' % (
    P, draw_date, len(rec['m38']), len(rec['m28']), len(rec['m24']),
    len(rec['nine']), ','.join(str(t) for t in rec.get('tails', [])), fn))
