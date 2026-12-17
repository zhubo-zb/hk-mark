import json, collections
d=json.load(open('thr9d.json'))
R=d['runs3']
print(len(R))
c=collections.Counter(r['end'][:4] for r in R)
print(sorted(c.items()))
