import json,son
T=json.load(open('timeline.json'));S=T['scenes'];L=lambda n:[l for l in T['lines'] if l['scene']==n]
import ast
src=open('audio3.py').read();a=src.index('S=[(');b=src.index('def tts');SS=eval(src[a+2:b])
t,sc,li,vo=son.voix(SS);assert abs(t-T['dur'])<.01 and sc==S
l9=L(9)[1];fin=l9['t']+l9['d'];k=T['knock']
C=[('moniteur',0,.10,S[1][1]),('moniteur',S[2][0],.07,S[2][1]-S[2][0]),('whoosh',S[1][0]-.2,.35),('boom',S[1][0],.55),('bebe',S[1][0]+.1,.30),('gasp',S[1][0]+.15,.22),
('whoosh',S[2][0]-.2,.25),('whoosh',S[3][0]-.2,.25),('boom',L(3)[1]['t']-.08,.5),('gym',L(3)[1]['t']-.05,.22),('tonnerre',S[4][0]-.1,.5),('pluie',S[4][0],.13,S[4][1]-S[4][0]),('valise',S[4][0]+.2,.35),
('whoosh',S[5][0]-.2,.3),('porte',k,.8),('grince',S[6][0]-.55,.35),('film',S[7][0],.16),('flash',S[7][0]-.02,.45),('boom',L(7)[1]['t']-.1,.6),('gasp',L(7)[1]['t']+L(7)[1]['d'],.2),
('whoosh',S[8][0]-.2,.25),('whoosh',S[9][0]-.2,.25),('ouvre',fin+.12,.6),('boom',fin+.35,.6),('gasp',fin+1.2,.35),('boom',fin+1.85,.6)]
son.mix(t,vo,C,'../film/p1/son.wav',[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)])
