# construit pN.js = moteur commun + mise en scene + export
import sys
n=sys.argv[1]
s=open('exp.js').read()
def r(a,b):
    global s;assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r("import TL from './timeline.json'",f"import TL from '../film/{n}/timeline.json'")
r("const K=o.kind==='kiwi'","const K=!!o.kind,PR={kiwi:[y=>1+.02*y,1],lemon:[y=>1-.06*y*y,1.08],orange:[y=>1.03,.96],avo:[y=>.92-.22*y-.04*y*y,1.2]}[o.kind]")
r("const ys=this.ys=K?1.0:1.13;const wd=y=>K?1+.02*y:.9+.2*y-.1*y*y;","const ys=this.ys=K?PR[1]:1.13;const wd=K?PR[0]:y=>.9+.2*y-.1*y*y;")
r("(o.noBody?0:1.95)+br","(o.noBody?0:1.95+(o.hy??0))+br")
r("this.limb=mat(K?0x9a6a38:0xee3a48","this.limb=mat(o.limb??(K?0x9a6a38:0xee3a48)")
r("  // body\n","""  if(o.hat){const b=mat(o.hat,{roughness:.9}),y=o.hatY??.72;mesh(cyl,b,[0,y,0],h,[.5,.03,.5]).rotation.z=-.08;mesh(cyl,b,[.02,y+.2*(o.hatH??1),0],h,[.31,.4*(o.hatH??1),.31]).rotation.z=-.08;mesh(cyl,mat(o.hatB??0x222222,{roughness:.6}),[.005,y+.06,0],h,[.318,.08,.318]).rotation.z=-.08}
  if(o.mono)mesh(new T.TorusGeometry(.2,.016,10,40),mat(0xd9b04a,{metalness:1,roughness:.2}),[.2,.11,.76],h);
  if(o.bow)[-1,1].forEach(q=>{const b=mesh(sph,mat(o.bow,{roughness:.7}),[.34+q*.13,.6,.3],h,[.13,.085,.06]);b.rotation.z=q*.35-.45});
  if(o.tiara){mesh(new T.TorusGeometry(.42,.022,10,50),mat(0xf0c14b,{metalness:1,roughness:.18}),[0,.66,.02],h).rotation.x=PI/2;for(let i=0;i<7;i++){const a=PI*(.15+.7*i/6);mesh(sph,mat(0xeaf6ff,{roughness:.05,metalness:.3}),[cos(a)*.43,.71+.05*sin(a),.02+sin(a)*.43],h,[.035,.06,.035])}}
  if(o.shades)[-1,1].forEach(q=>mesh(sph,mat(0x08080a,{roughness:.05}),[q*.215,.12,.74],h,[.2,.15,.05]));
  // body
""")
r("   this.parts=[];","""   if(o.sash)[0x1b3fa8,0xffffff,0xd21f2f].forEach((c,i)=>{const q=mesh(new T.TorusGeometry(.37,.03,10,60),mat(c,{roughness:.6}),[.045*(i-1),1.0+.05*(i-1),0],this.g);q.rotation.set(0,PI/2,0);const w=new T.Group();this.g.add(w);w.position.copy(q.position);q.position.set(0,0,0);w.rotation.z=.75;q.scale.set(.66,1,1);w.add(q)});
   if(o.apron){mesh(sph,mat(0xffffff,{roughness:.9}),[0,.93,tw*.3],this.g,[tw*.8,.33,tw*.5]);mesh(new T.CylinderGeometry(.235,.45,.54,30,1,true,-.62,1.24),mat(0xffffff,{roughness:.9,side:2}),[0,.695,.012],this.g)}
   this.parts=[];""")
r("const C={","const C={bri:new Fruit({fem:1,dress:1,cloth:0xf6f3ee,iris:0x2f7d4a,ph:.4,tiara:1}),mai:new Fruit({kind:'lemon',limb:0xe0b020,cloth:0x23304f,long:1,pant:0x1a2238,shoe:0x111111,sash:1,ph:1.1}),bbj:new Fruit({kind:'lemon',noBody:1,scale:.62,ph:.2}),pfi:new Fruit({scale:.55,cloth:0x2f6fd0,ph:1.3}),pki:new Fruit({kind:'kiwi',scale:.55,band:1,cloth:0x444444,ph:.8}),\n avo:new Fruit({kind:'avo',limb:0x5d7a2c,cloth:0x6b5a44,long:1,pant:0x4a4438,shoe:0x3a2a1c,hat:0x5a4632,hatY:.8,hy:.1,ph:.6}),avr:new Fruit({kind:'avo',limb:0x5d7a2c,cloth:0x15161c,pant:0x15161c,shoe:0x080808,suit:1,long:1,hat:0x101014,hatY:.8,hatH:1.5,hatB:0xb3202c,mono:1,hy:.1,ph:.6}),\n cle:new Fruit({kind:'orange',fem:1,dress:1,apron:1,limb:0xf08a1c,cloth:0x2c6e7f,iris:0x2a6fb0,bow:0xff5c8a,ph:.3}),cl2:new Fruit({kind:'orange',fem:1,limb:0xf08a1c,cloth:0xb3123e,long:1,pant:0x1a1a22,shoe:0xb3123e,iris:0x2a6fb0,bow:0xf0c14b,ph:.3}),cit:new Fruit({kind:'lemon',limb:0xe0b020,cloth:0x15161c,pant:0x15161c,shoe:0x080808,suit:1,long:1,stache:1,ph:1.7}),")
r("bb:new Fruit({kind:'kiwi',noBody:1","bb:new Fruit({kind:'kiwi',noBody:1")
i=s.index("const roses=new T.Group()")
s=s[:i]+"""
const tri=(g,x,y,z)=>{mesh(cyl,mat(0xc9a13b,{metalness:1,roughness:.3}),[x,y,z],g,[.025,2.6,.025]);[0x1b3fa8,0xffffff,0xd21f2f].forEach((c,i)=>box(.24,.95,.05,mat(c,{roughness:.9}),[x+.15+i*.235,y+.75,z],g,.02))};
const lustre=(g,x,y,z)=>{mesh(cyl,mat(0xc9a13b,{metalness:1,roughness:.3}),[x,y+1,z],g,[.02,2,.02]);mesh(new T.TorusGeometry(.55,.03,10,40),mat(0xc9a13b,{metalness:1,roughness:.2}),[x,y,z],g).rotation.x=PI/2;for(let i=0;i<8;i++){const a=i*PI/4;mesh(sph,glow(0xffd9a0,7),[x+cos(a)*.55,y+.12,z+sin(a)*.55],g,[.05,.09,.05])}};
const fleurs=(g,x,y,z,c)=>{mesh(cyl,mat(0xffffff,{roughness:.2}),[x,y,z],g,[.1,.26,.1]);for(let i=0;i<9;i++)mesh(sph,mat(c,{roughness:.8}),[x+cos(i*2.4)*.055*sqrt(i),y+.24+.03*(i%3),z+sin(i*2.4)*.055*sqrt(i)],g,[.08,.08,.08])};
{const g=mk('mairie');room(g,0xb89a6c,0x8a5a3a,-2.8);for(const x of[-2.75,-1.45,1.45,2.75]){mesh(cyl,mat(0xf2ece0,{roughness:.5}),[x,2.6,-2.45],g,[.17,5.2,.17]);box(.5,.2,.5,mat(0xf2ece0),[x,.1,-2.45],g);box(.5,.2,.5,mat(0xf2ece0),[x,4.6,-2.45],g)}
 for(const x of[-2.1,2.1])windowAt(g,x,2.75,-2.68,.85,2.3,0xbfe0ff);tri(g,-1.15,1.6,-2.35);tri(g,.55,1.6,-2.35);
 box(2.7,.95,.7,mat(0x5a3018,{roughness:.35}),[0,.48,-1.25],g,.05);box(2.85,.09,.85,mat(0x7a4524,{roughness:.3}),[0,.98,-1.25],g,.03);for(const x of[-.75,0,.75])box(.6,.6,.04,mat(0x7a4524,{roughness:.35}),[x,.5,-.89],g,.02);
 box(1.9,.03,9,mat(0xa5182a,{roughness:1}),[0,.012,2.2],g,.01);fleurs(g,-1.1,1.15,-1.2,0xffd6e2);fleurs(g,1.1,1.15,-1.2,0xffd6e2);lustre(g,0,4.1,-.6);
 for(const s of[-1,1])for(let k=0;k<3;k++){const x=s*(1.75+.0*k),z=.4+k*1.1;box(.62,.08,.6,mat(0xa5182a,{roughness:.9}),[x,.55,z],g);for(const a of[-.27,.27]){box(.05,1.25,.05,mat(0xc9a13b,{metalness:1,roughness:.3}),[x+a,.62,z+.27],g,.01);box(.05,.55,.05,mat(0xc9a13b,{metalness:1,roughness:.3}),[x+a,.27,z-.27],g,.01)}box(.55,.5,.06,mat(0xa5182a,{roughness:.9}),[x,1.0,z+.27],g)}}
const dl=new T.Group(),dr=new T.Group();{const g=mk('portes');box(12,.2,14,mat(0x8a5a3a,{roughness:.5}),[0,-.1,0],g);const w=mat(0xb89a6c,{roughness:.95});box(5,8,.2,w,[-3.9,4,-1.9],g,.01);box(5,8,.2,w,[3.9,4,-1.9],g,.01);box(2.76,4.4,.18,w,[0,5.6,-1.93],g,.01);const fr=mat(0xf2ece0,{roughness:.5});box(.2,3.5,.34,fr,[-1.45,1.75,-1.85],g);box(.2,3.5,.34,fr,[1.45,1.75,-1.85],g);box(3.3,.28,.4,fr,[0,3.5,-1.85],g);
 for(const[q,s]of[[dl,-1],[dr,1]]){q.position.set(s*1.36,0,-1.88);g.add(q);const m=mat(0x5a3018,{roughness:.4});box(1.35,3.3,.1,m,[-s*.68,1.66,0],q);for(const y of[.85,2.35])box(.95,1.15,.06,mat(0x7a4524,{roughness:.4}),[-s*.68,y,.05],q);mesh(sph,mat(0xffd257,{metalness:1,roughness:.2}),[-s*1.22,1.5,.12],q,[.07,.07,.07])}
 mesh(new T.PlaneGeometry(9,8),glow(0xfff0cf,1.5),[0,3,-6],g);box(1.9,.03,12,mat(0xa5182a,{roughness:1}),[0,.012,0],g,.01)}
const table=(g,x,z,c=0xffffff)=>{mesh(new T.CylinderGeometry(.62,.72,.92,40,1),mat(c,{roughness:.95}),[x,.46,z],g);mesh(cyl,mat(0xf5f1e8,{roughness:.2}),[x-.2,.94,z+.2],g,[.19,.02,.19]);mesh(cyl,mat(0xc9a13b,{metalness:1,roughness:.3}),[x+.2,.98,z],g,[.045,.1,.045]);mesh(cyl,mat(0xfff6e0),[x+.2,1.12,z],g,[.03,.2,.03]);mesh(sph,glow(0xffb050,14),[x+.2,1.27,z],g,[.022,.05,.022])};
{const g=mk('resto');room(g,0x5a1626,0x6a3a20,-3);for(const x of[-2.3,0,2.3]){box(1.5,3.2,.05,mat(0x7a2236,{roughness:.8}),[x,2.4,-2.87],g);box(1.35,3.05,.05,mat(0x5a1626,{roughness:.8}),[x,2.4,-2.85],g)}
 for(const x of[-1.15,1.15]){mesh(sph,glow(0xffc070,9),[x,2.95,-2.65],g,[.1,.17,.1]);mesh(cyl,mat(0xc9a13b,{metalness:1,roughness:.25}),[x,2.72,-2.7],g,[.05,.2,.05])}
 const q=mesh(new T.PlaneGeometry(2.7,1.35),txt('CITRONO','#ffc94a',512,256,'900 104px Inter'),[0,3.75,-2.78],g);q.castShadow=false;table(g,-1.75,-1.3);table(g,1.75,-1.3);table(g,-2.5,.9);table(g,2.5,.9);lustre(g,0,4.35,-.8);box(1.7,.03,9,mat(0x8c1a2c,{roughness:1}),[0,.012,2],g,.01)}
const arbre=(g,x,z)=>{mesh(cyl,mat(0x6a4a2a),[x,1,z],g,[.13,2,.13]);for(let k=0;k<5;k++)mesh(sph,mat(0x4f8a3a),[x+rnd()*.9-.45,2.3+rnd()*.9,z+rnd()*.4],g,[.7,.62,.66])};
{const g=mk('maison');mesh(new T.PlaneGeometry(40,24),glow(0x8fc4f0,1),[0,8,-14],g);box(30,.2,20,mat(0x7aa04e),[0,-.1,-4],g);box(30,.22,2.6,mat(0x9a968c,{roughness:.8}),[0,-.085,-1.6],g);box(30,.2,9,mat(0x33353b,{roughness:.6}),[0,-.092,4.2],g);for(let i=0;i<9;i++)box(1.3,.02,.12,mat(0xf2f2ea),[-12+i*2.9,.012,3.1],g,.005);
 box(5.2,3.9,2,mat(0xe6cfa4,{roughness:.95}),[1.2,1.95,-4.6],g);const rf=mesh(new T.ConeGeometry(4.1,1.7,4),mat(0xa8452f,{roughness:.9}),[1.2,4.7,-4.6],g,[1,1,.6]);rf.rotation.y=PI/4;box(1.1,2.3,.12,mat(0x2c6e7f),[1.9,1.15,-3.56],g);box(1.3,.12,.5,mat(0xffffff),[1.9,2.4,-3.4],g);windowAt(g,-.2,1.75,-3.56,1.1,1.1,0x35506e);
 arbre(g,-3.2,-4.5);arbre(g,-5,-6);arbre(g,5.2,-5.5);for(let i=0;i<5;i++)for(let k=0;k<4;k++)mesh(sph,glow(0xffffff,.95),[-7+i*3.4+k*.5,6.4+(i%2)*1.1+(k%2)*.2,-12],g,[.6,.38,.3])}
const limo=new T.Group();S.add(limo);{const b=mat(0x060608,{roughness:.12}),ch=mat(0xdddddd,{metalness:1,roughness:.12}),v=mat(0x15202c,{roughness:.03});box(5.6,.62,1.5,b,[0,.62,0],limo,.2);box(3.9,.62,1.3,b,[-.15,1.15,0],limo,.22);for(let i=0;i<4;i++)box(.82,.36,1.34,v,[-1.55+i*.93,1.17,0],limo,.06);box(5.4,.05,1.54,ch,[0,.62,0],limo,.02);
 limo.w=[];for(const x of[-1.95,1.95])for(const z of[-.68,.68]){const w=new T.Group();w.position.set(x,.36,z);limo.add(w);limo.w.push(w);mesh(cyl,mat(0x0a0a0a,{roughness:.8}),null,w,[.36,.24,.36]).rotation.x=PI/2;mesh(cyl,ch,null,w,[.2,.26,.2]).rotation.x=PI/2;for(let k=0;k<5;k++)box(.05,.34,.27,mat(0x333333),null,w,.01).rotation.z=k*PI/5}
 for(const z of[-.5,.5]){mesh(sph,glow(0xfff2c8,8),[2.78,.68,z],limo,[.06,.11,.15]);mesh(sph,glow(0xff2020,5),[-2.78,.7,z],limo,[.05,.08,.15])}}
const cle_=new T.Group();S.add(cle_);{const o=mat(0xf0c14b,{metalness:1,roughness:.15});mesh(new T.TorusGeometry(.1,.028,12,30),o,[0,.12,0],cle_);mesh(cyl,o,[0,-.1,0],cle_,[.025,.3,.025]);for(const y of[-.16,-.23])box(.09,.035,.03,o,[.05,y,0],cle_,.005)}
const photo2=photo.clone(true);S.add(photo2);{const k=photo2.children;k[k.length-2].material=mat(0x3f6a1c);k[k.length-1].material=mat(0xf08a1c);k[k.length-1].scale.set(.06,.065,.01)}
const plat=new T.Group();S.add(plat);{mesh(cyl,mat(0xf5f1e8,{roughness:.15}),null,plat,[.3,.025,.3]);mesh(sph,mat(0xc07a35,{roughness:.8}),[-.06,.1,0],plat,[.17,.1,.12]);mesh(sph,mat(0xe9c25a,{roughness:.6}),[.13,.07,.06],plat,[.09,.06,.09]);mesh(sph,mat(0x4f8a3a),[.1,.06,-.1],plat,[.09,.05,.07])}
const billets=new T.Group();S.add(billets);const BI=[...Array(34)].map(()=>{const b=mesh(new T.BoxGeometry(.3,.15,.008),mat(0x5fae6a,{roughness:.8}),null,billets);b.u=[rnd()*3.4-1.7,rnd(),rnd()*2.4-1.2,rnd()*6,.5+rnd()*.5];return b});
const coeurs=new T.Group();S.add(coeurs);const hs=new T.Shape();hs.moveTo(0,-.5);hs.bezierCurveTo(-.9,.1,-.55,.75,0,.32);hs.bezierCurveTo(.55,.75,.9,.1,0,-.5);const hg=new T.ExtrudeGeometry(hs,{depth:.18,bevelEnabled:true,bevelSize:.09,bevelThickness:.09,bevelSegments:4,curveSegments:16});const CO=[...Array(9)].map((_,i)=>{const b=mesh(hg,mat(0xff2f5e,{roughness:.2}),null,coeurs);b.u=[rnd()*2.4-1.2,i/9,rnd()*.8-.2,rnd()*6];return b});
"""+s[i:]
r("0xffffff,2,.6]};","0xffffff,2,.6],mairie:[0xfff0d8,2.2,[2.5,6,5],0xffc890,2.2,.4],portes:[0xfff0d8,1.7,[2,5,5],0xfff0c8,4,.4],resto:[0xffd9b0,1.9,[2.5,6,5],0xff9a50,2.4,.3],maison:[0xfff2dc,3,[3,7,6],0xcfe6ff,2,.6]};")
r("for(const o of[bundle,db,suit,photo,roses])","for(const o of[bundle,db,suit,photo,roses,limo,cle_,plat,billets,coeurs,photo2])")
r("S.fog=set==='street'","S.fog=false&&set==='street'")
i=s.index("const SC=[");j=s.index("// ---------- composite")
mid=open(n+'_scenes.js').read()
s=s[:i]+"""
const back=(a,b,x)=>{const u=cl((x-a)/(b-a))-1;return 1+2.7*u*u*u+1.7*u*u};
const pas=(w,h=.13,l=.24)=>{const st=k=>[k,.07+max(0,cos(w+(k>0?PI:0)))*h,sin(w+(k>0?PI:0))*l];return{fl:st(-.14),fr:st(.14),y:abs(sin(w))*.035}};
const tenir=(who,obj,h,dy=0,dz=0,dx=0)=>{obj.visible=true;C[who].root.updateMatrixWorld();obj.position.copy(C[who].root.localToWorld(V(h[0]+dx,h[1]+dy,h[2]+dz)))};
const choc=(t,a,k=.06)=>{const d=t-a;return d>0&&d<.45?k*(1-d/.45):0};
const secoue=(t,k)=>[sin(t*91)*k,cos(t*77)*k];
const pleut=t=>{};
"""+mid+s[j:]
i=s.index("window.ov=")
j=s.index("document.fonts.load(",i)
s=s[:i]+"""window.ov=f=>{const t=f/TL.fps;let i=TL.scenes.findIndex(s=>t<s[1]);x.clearRect(0,0,W,H);x.filter='none';
 for(const[a,b,s,y,z,c,p]of META.titres)if(t>=a&&t<b)big(s,y,z,c,p?lerp(p,1,ss(0,.2,t-a)):1);
 window.SY=META.sy?.[i]??1390;subs(t);return cv.toDataURL('image/png')};window.meta=()=>JSON.stringify(META);
"""+s[j:]
open(n+'.js','w').write(s)
