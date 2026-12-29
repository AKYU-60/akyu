import sys,json,son,textes,pickle
for n in('P2','P3'):
    t,sc,li,vo=son.voix(getattr(textes,n));json.dump(dict(fps=24,dur=t,scenes=sc,lines=li,booms=[]),open(f'../film/{n.lower()}/timeline.json','w'));pickle.dump(vo,open(f'../film/{n.lower()}/voix.pkl','wb'))
    print(n,t);[print(l['scene'],l['who'],round(l['t']-sc[l['scene']][0],2),round(l['d'],2),round(sc[l['scene']][1]-sc[l['scene']][0],2),' '.join(w[1] for w in l['words'])) for l in li]
