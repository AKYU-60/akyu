import json,os,subprocess,hashlib,concurrent.futures as cf,soundfile as sf,io
ID=dict(nar='pNInz6obpgDQGcFmaJgB',fio='TX3LPaxmHKxFdv7VOQHJ',fra='cgSgspJ2msm6clMCkdW9',mam='pFZP5JQG7iQjIQuC4Bku',kiw='N2lVS1w4EtoT3dr4eOWO',mai='pqHfZKP75CvOlQylNhV4',kid='FGY2WhTYpPnrIDTdsKH5',cle='EXAVITQu4vr4xnSDxMaL',cit='SOYHLrjzK2X1ezoPC6cr',avo='JBFqnCBsd6RMkjVDRZzb')
FX=dict(nar=['-af','atempo=1.1'],kid=['-af','asetrate=44100*1.28,aresample=44100,atempo=0.86'])
TAG={"Fraisa vient":"[storytelling]","Mais quand":"[dramatic]","Pourquoi il":"[shocked]","Et en plus":"[shouting]","Je te jure":"[crying]","Mais Fraisio":"[suspicious]","C'est Kiwano":"[dramatic]","Alors il fait":"[sad]","Trois ans":"[storytelling]","Un soir":"[mysterious]","Mon fils":"[elderly woman, sorrowful]","Sur la photo":"[mysterious]","C'était un kiwi":"[shocked]","C'était mon fils":"[crying]","C'est trop tard":"[angry]","Et devinez":"[curious]"}
def fichier(who,t):
    txt=next(v for k,v in TAG.items() if t.startswith(k))+' '+t
    o='../el/l/'+who+'-'+hashlib.md5((ID[who]+txt).encode()).hexdigest()[:8]+'.mp3'
    if not os.path.exists(o):
        r=subprocess.run(['curl','-s','-m','60','-o',o+'.tmp','-w','%{http_code}','-X','POST',f'https://api.elevenlabs.io/v1/text-to-speech/{ID[who]}?output_format=mp3_44100_128','-H','Content-Type: application/json','-d',json.dumps(dict(text=txt,model_id='eleven_v4',language_code='fr'))],capture_output=True,text=True)
        if r.stdout!='200':raise SystemExit(r.stdout+open(o+'.tmp').read()[:400])
        os.rename(o+'.tmp',o)
    return o
def say(who,t):
    w=subprocess.run(['ffmpeg','-v','error','-i',fichier(who,t),*FX.get(who,[]),'-ac','1','-ar','44100','-f','wav','-'],capture_output=True).stdout
    return sf.read(io.BytesIO(w),dtype='float32')
