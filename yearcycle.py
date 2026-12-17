# -*- coding: utf-8 -*-
"""新信息维度检验：年周期对齐（去年同一 period 的开奖对本期的影响）
另附：本期号与上年同号位（同 period）生肖/尾/号码的重合度
"""
import json
import collections

ao = json.load(open('ao_draws.json', encoding='utf-8'))
# period 每年重编，取 (year, period)
by_yp = {}
for r in ao:
    by_yp[(r['date'][:4], r['period'])] = r

def shengxiao(n, year):
    # 用 2026 年基准推：2026 年 1 号=马（按现行生肖表 2026 马年）
    z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
    return z[(n - 1) % 12]

rows = []
for r in ao:
    year = r['date'][:4]
    prev = by_yp.get((str(int(year) - 1), r['period']))
    if not prev:
        continue
    rows.append((r, prev))

print('可对齐期数:', len(rows))
n = len(rows)

def rate(f):
    h = sum(1 for r, p in rows if f(r, p))
    print('  %-46s %4d/%4d = %.2f%%' % (f.__doc__, h, n, h * 100.0 / n))

# 1) 去年同期特码 = 本期特码
def f1(r, p): '去年同期特码与本期特码相同'; return r['sp'] == p['sp']
# 2) 去年同期特尾 = 本期特尾
def f2(r, p): '去年同期特尾与本期特尾相同'; return r['sp'] % 10 == p['sp'] % 10
# 3) 本期特码落在"去年同期 6 个平码+特码"里（7 码）
def f3(r, p): '本期特码落在去年同期 7 个号码中'; return r['sp'] in set(p['nums'] + [p['sp']])
# 4) 去年同期特码的生肖是否出现在本期 7 个号中
def f4(r, p): '本期特码生肖 = 去年同期特码生肖'; return shengxiao(r['sp'], r['date'][:4]) == shengxiao(p['sp'], p['date'][:4])

print('基准：特码命中率 1/49 = 2.04%%；特尾命中率 10.00%%；7 码覆盖 14.29%%')
rate(f1); rate(f2); rate(f3); rate(f4)

# 5) 组合检验：去年同期特尾 是否在"近 3 期实际开出的尾巴"里 → 预测本期
print()
print('信息增益检验：用「去年同期特尾」替换/加入 7 尾池')
tails = set()
tab = collections.Counter()
hit = 0
tot = 0
for r, p in rows:
    ytail = p['sp'] % 10
    # 只看：7 尾池里是否含去年同期特尾，且该尾是否本期命中（不能前视，只做统计）
    tab[ytail] += 1
print('  去年同期特尾 10 个尾的分布（应≈均匀，偏差大才可能有周期）：')
for t in range(10):
    print('    尾%d: %d' % (t, tab[t]))
