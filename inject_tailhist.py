# -*- coding: utf-8 -*-
"""把逐期 7 尾真实记录（tail_hist.json → TAIL_HIST）注入页面与模板，
并让历史记录里的「推荐尾数」改用真实 7 尾（无记录期跳过，不回退旧锚尾±3）。"""
import json
import re
import shutil

DATA = json.load(open('tail_hist.json', encoding='utf-8'))
OLD = "if(key==='tail'){if(!prev||!prev.pingmas||prev.pingmas.length<2)return []; var anc=(prev.pingmas[0]+prev.pingmas[1])%10;var out=[]; for(var d=-3;d<=3;d++)out.push((anc+d+10)%10); out.sort(function(a,b){return a-b;});return out;}"
NEW = (
    "if(key==='tail'){var _tp=(recs[i]&&recs[i].period!==undefined)?String(recs[i].period):String(cur.period);"
    "var _th=(typeof TAIL_HIST!=='undefined'&&TAIL_HIST&&TAIL_HIST[_tp])?TAIL_HIST[_tp]:null;"
    "if(_th){var _ra=String(_th).split(' '),_oo=[];for(var _q=0;_q<_ra.length;_q++){var _v=parseInt(_ra[_q],10);if(!isNaN(_v))_oo.push(_v);}return _oo;}"
    "return [];}"
)
VARBLOCK = 'var TAIL_HIST=' + json.dumps(DATA['p'], ensure_ascii=False, separators=(',', ':')) + \
           ';var TAIL_HIST_META=' + json.dumps({'n': DATA['n'], 'rate': DATA['rate'],
                                                'from': min(DATA['p']), 'to': max(DATA['p']),
                                                'label': DATA['label']}, ensure_ascii=False, separators=(',', ':')) + ';'

for path in ('港彩澳彩预测.html', 'page28_tpl.html'):
    try:
        s = open(path, encoding='utf-8').read()
    except FileNotFoundError:
        print('跳过（不存在）', path)
        continue
    if 'TAIL_HIST=' in s:
        print('!! %s 已注入过，跳过' % path)
        continue
    pat = re.compile(r"if\(key==='tail'\)\{if\(!prev.*?out\.sort\(function\(a,b\)\{return a-b;\}\);return out;\}", re.S)
    if not pat.search(s):
        print('!! %s 未找到旧 tail 分支' % path)
        continue
    shutil.copyfile(path, path + '.bak_tailhist')
    s = pat.sub(lambda m: NEW, s, count=1)
    # 数据块插到 TAILPICK 定义之后
    m = re.search(r'var TAILPICK=.*?;\s*', s, re.S)
    idx = m.end()
    s = s[:idx] + VARBLOCK + s[idx:]
    open(path, 'w', encoding='utf-8').write(s)
    print('注入成功', path, len(s))
