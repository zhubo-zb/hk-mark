# -*- coding: utf-8 -*-
import json

F = json.load(open("six336.json"))
pick = F["pick"]
cnt = F["cnt"]
ZOD = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]
CODES = {"马": [1, 13, 25, 37, 49], "鼠": [7, 19, 31, 43], "牛": [6, 18, 30, 42],
         "虎": [5, 17, 29, 41], "兔": [4, 16, 28, 40], "龙": [3, 15, 27, 39],
         "蛇": [2, 14, 26, 38], "羊": [12, 24, 36, 48], "猴": [11, 23, 35, 47],
         "鸡": [10, 22, 34, 46], "狗": [9, 21, 33, 45], "猪": [8, 20, 32, 44]}

css = """
*{box-sizing:border-box}
body{margin:0;background:#141019;color:#eae6f0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;
padding:18px 14px 34px;max-width:390px;margin:0 auto}
h1{font-size:19px;margin:0 0 4px}
.sub{color:#9a92a8;font-size:12px;margin-bottom:16px}
.card{background:#1e1926;border:1px solid #2e2739;border-radius:14px;padding:14px;margin-bottom:13px}
.six{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:9px}
.six span{background:#2a2233;border:1px solid #3a3049;color:#ffd76a;font-size:19px;
font-weight:700;padding:6px 13px;border-radius:10px}
.cnt{color:#8e86a0;font-size:12px}
.row{display:flex;align-items:center;gap:9px;padding:8px 0;border-bottom:1px dashed #2b2435}
.row:last-child{border-bottom:0}
.zx{flex:0 0 26px;font-size:17px;font-weight:700;color:#58d68d}
.nb{display:flex;flex-wrap:wrap;gap:5px}
.b{background:#241d2e;border:1px solid #382e47;border-radius:7px;padding:3px 6px;font-size:13px;
font-variant-numeric:tabular-nums}
.all{font-size:13.5px;line-height:1.9;color:#cfc7dc}
.all span{display:inline-block;white-space:nowrap;margin:0 5px 3px 0;font-variant-numeric:tabular-nums}
.k{color:#8e86a0;font-size:11.5px;margin-top:8px;line-height:1.7}
.hit{color:#58d68d;font-weight:700}
.heat{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}
.heat i{font-style:normal;font-size:11px;padding:2px 6px;border-radius:5px;background:#241d2e;
border:1px solid #382e47;color:#8e86a0}
.heat i.z{background:#2a2233;border-color:#5a4a2a;color:#ffd76a}
.heat i b{color:#58d68d;font-size:12px}
"""

b = []
b.append('<h1>336 期六肖</h1>')
b.append('<div class="sub">2026-12-02 星期三 · 澳彩 · 本命马年</div>')

b.append('<div class="card"><div class="six">' + "".join("<span>%s</span>" % z for z in pick) + '</div>')
b.append('<div class="cnt">共 25 码（马 5 码，其余各 4 码）</div></div>')

rows = []
for z in pick:
    rows.append('<div class="row"><div class="zx">%s</div><div class="nb">%s</div></div>'
                % (z, "".join('<span class="b">%02d</span>' % x for x in CODES[z])))
b.append('<div class="card">' + "".join(rows) + '</div>')

b.append('<div class="card"><div class="all">' + "".join("<span>%02d</span>" % x for x in F["nums"]) + '</div>')
b.append('<div class="k">上期 335 期（12-01）开 特 <b>22 鸡</b> —— 上一版六肖（虎兔鸡鼠牛马）'
         '<span class="hit">命中</span></div></div>')

b.append('<div class="card"><div class="cnt" style="margin-bottom:2px">近 10 期（326–335）特肖计数</div>')
b.append('<div class="heat">')
for z in ZOD:
    c = cnt[z]
    b.append('<i class="%s">%s<b>%d</b></i>' % ("z" if z in pick else "", z, c))
b.append('</div>')
b.append('<div class="k">取法：按出现次数冷序排，并列按传统生肖序（鼠牛虎兔龙蛇马羊猴鸡狗猪）；'
         '取前五，第六位留给本命马。<br>本期 0 次的是虎、兔、龙，1 次里按序取到鼠、牛，'
         '第六位补马——和上一版同一套规则。</div></div>')

html = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>336期六肖</title><style>' + css + '</style></head><body>'
        + "".join(b) + '</body></html>')
open("六肖336.html", "w", encoding="utf-8").write(html)
print("ok", len(html))
