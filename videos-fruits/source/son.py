"""Bande-son commune aux films : voix ElevenLabs, piano, bruitages ElevenLabs. mix(S, cues, sortie, humeur)"""
import json,re,io,subprocess,numpy as np,soundfile as sf,el
SR=44100;FPS=24
def lit(p,af=None):
    w=subprocess.run(['ffmpeg','-v','error','-i',p,*(['-af',af] if af else []),'-ac','1','-ar',str(SR),'-f','wav','-'],capture_output=True).stdout
    x=sf.read(io.BytesIO(w))[0];return x/max(1e-6,abs(x).max())
def lp(x,a):return np.convolve(x,np.ones(a)/a,'same')
def voix(S):
    with el.cf.ThreadPoolExecutor(2) as ex:list(ex.map(lambda l:el.fichier(l[0],l[1]),[l for s in S for l in s[1]]))
    t=0;scenes=[];lines=[];voice=[]
    for si,(pre,ls,post) in enumerate(S):
        s0=t;t+=pre
        for who,txt,g in ls:
            x,_=el.say(who,txt);i=np.where(abs(x)>.012)[0];x=x[max(0,i[0]-1000):i[-1]+3000];x=x/np.sqrt((x[abs(x)>.02]**2).mean())*.17;voice.append((t,x));d=len(x)/SR
            hop=SR//FPS;env=[float(min(1,np.sqrt((x[i:i+hop]**2).mean())*4.5)) for i in range(0,len(x),hop)]
            w=[];parts=re.sub(r' ([?!]+)',lambda m:'\u00a0'+m[1],txt).split(' ');tot=sum(len(p)+2 for p in parts);c=0
            for p in parts:w.append([t+d*c/tot,p]);c+=len(p)+2
            lines.append(dict(scene=si,who=who,t=t,d=d,env=env,words=w));t+=d+g
        t+=post;t=round(t*FPS)/FPS;scenes.append([s0,t])
    return t,scenes,lines,voice
def mix(t,voice,cues,sortie,accords,tempo=.375,gate_fin=.5):
    """cues : (fichier, debut, volume[, duree boucle])"""
    N=int(t*SR);v=np.zeros(N+SR*4);mus=np.zeros(N+SR*4);fx=np.zeros(N+SR*4);amb=np.zeros(N+SR*4)
    def add(b,at,x):
        i=max(0,int(at*SR));x=x[:max(0,len(b)-i)];b[i:i+len(x)]+=x
    for a,x in voice:add(v,a,x)
    def note(m,d,g):
        f=440*2**((m-69)/12);q=np.arange(int(d*SR))/SR;return g*sum(np.sin(2*np.pi*f*k*(1+.0003*k*k)*q)*np.exp(-q*(1.1+.6*k))/k**1.4 for k in range(1,7))*np.minimum(1,q/.004)
    b=0;i=0
    while b<t:
        c=accords[i%len(accords)];add(mus,b,note(c[0],4,.16))
        for j,k in enumerate((1,2,3,2,1,2,3,2)):add(mus,b+j*tempo,note(c[k]+(12 if j%4==2 else 0),2.5,.075))
        if i%2==0:add(mus,b,note(c[3]+12,4,.09))
        q=np.arange(int(tempo*8*SR))/SR;pad=sum(np.sin(2*np.pi*440*2**((m-69)/12)*q*(1+e)) for m in c[1:] for e in(-.002,.002))*np.sin(np.pi*q/q[-1]);add(mus,b,pad*.012)
        b+=tempo*8;i+=1
    rng=np.random.default_rng(1);ir=rng.normal(size=SR*2)*np.exp(-np.arange(SR*2)/SR*3.2);L=len(mus)+len(ir)
    wet=np.fft.irfft(np.fft.rfft(mus,L)*np.fft.rfft(lp(ir,6),L),L)[:len(mus)];mus+=wet/abs(wet).max()*abs(mus).max()*.45
    for c in cues:
        x=lit('../el/sfx/'+c[0]+'.mp3')
        if len(c)>3:
            n=int(c[3]*SR);f=int(.25*SR);y=np.zeros(n+len(x));k=0
            while k<n:
                z=x.copy();z[:f]*=np.linspace(0,1,f);z[-f:]*=np.linspace(1,0,f);y[k:k+len(z)]+=z;k+=len(x)-f
            x=y[:n];x[-f:]*=np.linspace(1,0,f);add(amb,c[1],x*c[2])
        else:add(fx,c[1],x*c[2])
    duck=1-.6*np.clip(lp(abs(v),8820)*14,0,1);gate=np.ones(len(v));f0=int((t-gate_fin)*SR);gate[f0:]=np.clip(1-(np.arange(len(v)-f0)/SR)/gate_fin,0,1)
    o=np.tanh((v*1.15+mus*.55*duck+fx*.8*(1-.25*(1-duck))+amb*.8*(.55+.45*duck))*gate)[:N];sf.write(sortie,o/abs(o).max()*.9,SR)
