"""stand-in word times until the real voice is there"""
import json,re
S=open('script.txt').read(); t=.25; o=[]
for w in S.split():
    if w=='/': t+=.35; continue
    d=.13+.045*len(re.sub(r'\W','',w)); o.append(dict(t=w,a=round(t,3),b=round(t+d,3))); t+=d+.03+(.34 if w.rstrip('”"')[-1:] in '.!?' else .14 if w[-1]==',' else 0)
json.dump(o,open('audio/words.json','w')); print(len(o),t)
