import * as T from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import TL from './timeline.json';
const W=1080,H=1920,{sin,cos,PI,abs,min,max,sqrt}=Math;
const V=(x,y,z)=>new T.Vector3(x,y,z),cl=(x,a=0,b=1)=>min(b,max(a,x)),lerp=(a,b,u)=>a+(b-a)*u,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H,false);
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.toneMapping=T.ACESFilmicToneMapping;
const S=new T.Scene(),cam=new T.PerspectiveCamera(32,W/H,.1,80);
S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture;
const key=new T.DirectionalLight(0xffffff,2);key.castShadow=true;key.shadow.mapSize.set(1536,1536);Object.assign(key.shadow.camera,{left:-4,right:4,top:5,bottom:-3,near:.5,far:25});key.shadow.bias=-.0006;key.shadow.normalBias=.03;key.shadow.radius=4;
const rim=new T.DirectionalLight(0xffffff,2),p1=new T.PointLight(0xffffff,0,12),p2=new T.PointLight(0xffffff,0,12);S.add(key,key.target,rim,p1,p2);
const mat=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.65,...o}),glow=(c,i=2)=>new T.MeshStandardMaterial({color:0,emissive:c,emissiveIntensity:i});
const mesh=(g,m,p,parent,s)=>{const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;if(p)o.position.set(...p);if(s)o.scale.set(...s);parent?.add(o);return o};
const box=(w,h,d,m,p,par,r=.04)=>mesh(new RoundedBoxGeometry(w,h,d,3,min(r,w/2.1,h/2.1,d/2.1)),m,p,par);
const sph=new T.SphereGeometry(1,40,28),lowS=new T.SphereGeometry(1,8,6),half=new T.SphereGeometry(1,28,16,0,2*PI,0,PI/2),cyl=new T.CylinderGeometry(1,1,1,20),cap=new T.SphereGeometry(1,20,14);
function txt(s,c,w=512,h=256,f='900 150px Inter'){const k=document.createElement('canvas');k.width=w;k.height=h;const x=k.getContext('2d');x.font=f;x.textAlign='center';x.textBaseline='middle';x.shadowColor=c;x.shadowBlur=30;x.fillStyle=c;for(let i=0;i<3;i++)x.fillText(s,w/2,h/2);x.shadowBlur=0;x.fillStyle='#fff';x.globalAlpha=.55;x.fillText(s,w/2,h/2);const t=new T.CanvasTexture(k);t.colorSpace=T.SRGBColorSpace;return new T.MeshBasicMaterial({map:t,transparent:true,toneMapped:false,depthWrite:false})}

// ---------- characters ----------
const up=V(0,1,0);
function bone(o,a,b,r){o.position.copy(a).add(b).multiplyScalar(.5);const d=b.clone().sub(a),l=d.length();o.scale.set(r,l,r);o.quaternion.setFromUnitVectors(up,d.normalize())}
class Fruit{
 constructor(o){this.o=o;const K=o.kind==='kiwi';this.K=K;this.root=new T.Group();this.g=new T.Group();this.root.add(this.g);
  const skin=o.skin??(K?0x8a5a2b:0xe3142b);
  this.sk=K?mat(skin,{roughness:.95}):new T.MeshPhysicalMaterial({color:skin,roughness:.38,clearcoat:.6,clearcoatRoughness:.25});
  this.limb=mat(K?0x9a6a38:0xee3a48,{roughness:.55});this.cloth=mat(o.cloth??0x3366aa,{roughness:.85});
  const h=this.head=new T.Group();this.g.add(h);
  this.r=.7;const ys=this.ys=K?1.0:1.13;const wd=y=>K?1+.02*y:.9+.2*y-.1*y*y;
  this.map=v=>V(v.x*wd(v.y),v.y*ys,v.z*wd(v.y)).multiplyScalar(this.r);
  this.surf=(x,y)=>{const yy=y/ys/this.r,s=wd(yy)*this.r,q=x/s;return V(x,y,sqrt(max(0,1-yy*yy-q*q))*s)};
  const geo=new T.SphereGeometry(1,64,48),pa=geo.attributes.position;for(let i=0;i<pa.count;i++){const v=this.map(V(pa.getX(i),pa.getY(i),pa.getZ(i)));pa.setXYZ(i,v.x,v.y,v.z)}geo.computeVertexNormals();mesh(geo,this.sk,null,h);
  // seeds / fuzz
  const n=K?3600:150,pts=[];for(let i=0;i<n;i++){const y=1-2*(i+.5)/n,a=i*2.39996,q=sqrt(1-y*y);let d=V(cos(a)*q,y,sin(a)*q);if(K)d.add(V(rnd()-.5,rnd()-.5,rnd()-.5).multiplyScalar(.06)).normalize();
   const p=this.map(d);const face=d.z>0&&((p.x/.46)**2+((p.y-.1)/.25)**2<1||(p.x/.27)**2+((p.y+.3)/.15)**2<1);if(face||(!K&&d.y>.88))continue;pts.push([p,d])}
  const im=new T.InstancedMesh(K?new T.ConeGeometry(.0065,.075,3):lowS,K?mat(0xffffff,{roughness:1}):mat(0xffd76a,{roughness:.4}),pts.length),D=new T.Object3D();
  pts.forEach(([p,d],i)=>{D.position.copy(p);const e=d.clone();if(K)e.add(V(rnd()-.5,rnd()-.9,rnd()-.5).multiplyScalar(.8)).normalize();D.quaternion.setFromUnitVectors(up,e);K?D.scale.setScalar(.7+rnd()*.6):D.scale.set(.017,.008,.028);D.updateMatrix();im.setMatrixAt(i,D.matrix);if(K)im.setColorAt(i,new T.Color(o.hair??0xa8763c).multiplyScalar(.65+rnd()*.7))});h.add(im);
  if(!K){const lm=mat(o.leaf??0x3fa535,{roughness:.5});for(let i=0;i<9;i++){const a=i/9*2*PI,b=new T.Group();b.position.y=ys*this.r*.93;b.rotation.y=a;const l=mesh(sph,lm,[0,.0,.27],b,[.115,.03,.31]);l.rotation.x=.42+(i%2)*.16;h.add(b)}const st=mesh(cyl,lm,[0,ys*this.r+.1,0],h,[.035,.24,.035]);st.rotation.z=.2}
  else mesh(sph,mat(0x4a2f16),[0,ys*this.r,0],h,[.1,.05,.1]);
  // eyes
  this.eyes=[-1,1].map(s=>{const e=new T.Group(),p=this.surf(s*.215,.12);e.position.set(p.x,p.y,p.z-.075);e.scale.set(.175,.215,.15);h.add(e);
   mesh(sph,mat(0xffffff,{roughness:.12}),null,e).castShadow=false;const ir=new T.Group();e.add(ir);
   const disc=(r,c,z,x=0,y=0,m)=>mesh(sph,m??mat(c,{roughness:.1}),[x,y,z],ir,[r,r,.1]);
   disc(.52,o.iris??0x5b3416,.9);disc(.33,0x050505,.95);disc(.15,0,1.02,.17,.22,new T.MeshBasicMaterial({color:0xffffff}));disc(.07,0,1.03,-.18,-.2,new T.MeshBasicMaterial({color:0xffffff}));
   const lid=mesh(half,this.sk,null,e,[1.09,1.09,1.1]);lid.castShadow=false;
   if(o.fem)for(let i=0;i<4;i++){const L=mesh(new T.ConeGeometry(.055,.5,6),mat(0x140808),null,lid);const a=(s>0?-.15:PI+.15)+(s>0?1:-1)*i*.33;const dir=V(cos(a),.12,sin(a)).normalize();L.position.copy(dir).multiplyScalar(1.13);L.quaternion.setFromUnitVectors(up,dir.clone().add(V(0,.0,.5)).normalize())}
   const br=mesh(new T.CapsuleGeometry(o.fem?.022:.042,.2,6,12),mat(o.brow??0x2a0d08,{roughness:.9}),null,h);
   return{e,ir,lid,br,s}});
  // mouth
  const m=this.mouth=new T.Group();h.add(m);this.mo=mesh(sph,mat(0x3a0508,{roughness:.4}),null,m);this.tg=mesh(sph,mat(0xff6b7d,{roughness:.3}),null,m);this.te=mesh(sph,mat(0xffffff,{roughness:.2}),null,m);this.mo.castShadow=this.tg.castShadow=this.te.castShadow=false;
  this.lipM=mat(o.fem?0xff5c8a:0x4a0a0c,{roughness:.3});this.lip=mesh(new T.BufferGeometry(),this.lipM,null,h);this.lip.castShadow=false;
  this.tears=[...Array(8)].map(()=>mesh(sph,new T.MeshPhysicalMaterial({color:0xbfe8ff,roughness:.05,clearcoat:1,transparent:true,opacity:.85}),null,h));
  [-1,1].forEach(s=>{const p=this.surf(s*.4,-.13);const c=mesh(sph,new T.MeshBasicMaterial({color:K?0xd97b4a:0xff6f86,transparent:true,opacity:K?.3:.4}),[p.x,p.y,p.z-.006],h,[.1,.065,.02]);c.rotation.y=s*.62;c.castShadow=false});
  if(o.fem&&!o.old)[-1,1].forEach(s=>mesh(sph,mat(0xffd54a,{metalness:1,roughness:.2}),[s*.6,-.22,.12],h,[.05,.05,.05]));
  if(o.old){const w=mat(0xe9e6ea,{roughness:.9});mesh(sph,w,[0,.93,-.05],h,[.27,.23,.27]);for(let i=0;i<13;i++){const a=PI*(i/12);mesh(sph,w,[cos(a)*.52,.5+sin(a)*.13,.28],h,[.13,.12,.14])}
   const gm=mat(0xc9a13b,{metalness:1,roughness:.25});[-1,1].forEach(s=>mesh(new T.TorusGeometry(.215,.018,10,40),gm,[s*.225,.1,.78],h));mesh(cyl,gm,[0,.13,.8],h,[.013,.05,.013]).rotation.z=PI/2}
  if(o.stache)[-1,1].forEach(s=>{const c=mesh(sph,mat(0x2c1a0c,{roughness:1}),[s*.12,-.17,.7],h,[.15,.05,.05]);c.rotation.z=-s*.25});
  if(o.beret){const b=mat(0x26304a,{roughness:.95});const q=mesh(sph,b,[.08,.66,0],h,[.6,.16,.58]);q.rotation.z=-.15}
  if(o.band)mesh(new T.TorusGeometry(.655,.055,12,60),mat(0xff2f5e,{roughness:.8}),[0,.38,0],h).rotation.x=PI/2,h.children.at(-1).scale.set(.99,.99,1.5);
  // body
  this.mus=o.mus?1.45:1;const tw=this.tw=(o.fem?.27:.31)*this.mus;
  if(!o.noBody){this.torso=mesh(sph,this.cloth,[0,.98,0],this.g,[tw,.42,tw*.72]);
   if(o.dress){const sk=mesh(new T.CylinderGeometry(.2,.46,.62,32,1,true),this.cloth,[0,.68,0],this.g);this.cloth.side=T.DoubleSide;this.skirt=sk}
   if(o.suit){const wm=mat(0xffffff,{roughness:.7});mesh(sph,wm,[0,1.05,tw*.36],this.g,[.13,.3,tw*.42]);[-1,1].forEach(s=>{const b=mesh(new T.ConeGeometry(.055,.13,12),mat(0xc81e3a),[s*.06,1.24,tw*.78],this.g);b.rotation.z=s*PI/2});mesh(sph,mat(0xffffff),[.24,1.12,tw*.62],this.g,[.055,.055,.04])}
   if(o.mus&&!o.suit)[-1,1].forEach(s=>mesh(sph,this.cloth,[s*.19,1.12,.2],this.g,[.21,.17,.15]));
   if(o.shawl){const q=mesh(new T.ConeGeometry(.5,.5,32,1,true),mat(o.shawl,{side:T.DoubleSide,roughness:1}),[0,1.12,0],this.g)}
   this.parts=[];const sl=o.bare?this.limb:this.cloth,pant=mat(o.pant??0x27314f,{roughness:.9});
   this.arms=[-1,1].map(s=>({s,a:mesh(cyl,sl,null,this.g),b:mesh(cyl,o.long?sl:this.limb,null,this.g),j:mesh(cap,o.long?sl:this.limb,null,this.g),k:mesh(cap,sl,null,this.g),h:mesh(cap,this.limb,null,this.g),t:mesh(cap,this.limb,null,this.g)}));
   this.legs=[-1,1].map(s=>({s,a:mesh(cyl,o.dress?this.limb:pant,null,this.g),b:mesh(cyl,o.dress?this.limb:pant,null,this.g),j:mesh(cap,o.dress?this.limb:pant,null,this.g),f:mesh(cap,mat(o.shoe??0xf2f2f2),null,this.g)}))}
  this.root.scale.setScalar(o.scale??1)}
 pose(p,t){const o=this.o;p={x:0,y:0,z:0,ry:0,lean:0,hx:0,hy:0,hz:0,L:[-.42,.72,.12],R:[.42,.72,.12],fl:[-.15,.07,.03],fr:[.15,.07,.03],smile:.3,talk:0,brow:0,raise:0,lid:-.5,lx:0,ly:0,tears:0,eye:1,legs:true,bob:1,...p};
  this.root.position.set(p.x,p.y,p.z);this.root.rotation.set(0,p.ry,0);this.g.rotation.x=p.lean;const br=sin(t*2.3+(o.ph??0))*.012*p.bob;
  this.head.position.set(0,(o.noBody?0:1.95)+br+p.talk*.012,.03);this.head.rotation.set(p.hx-p.talk*.05,p.hy+sin(t*1.3)*.02*p.bob,p.hz+sin(t*1.7+(o.ph??0))*.02*p.bob);
  const bt=(t+(o.ph??0))%2.9,bl=bt<.16?sin(bt/.16*PI):0;
  for(const E of this.eyes){E.e.scale.set(.175*p.eye,.215*p.eye,.15);E.ir.rotation.set(-p.ly,p.lx,0);E.lid.rotation.x=lerp(p.lid-.35,1.5,bl);const y=.41+p.raise*.09+(p.eye-1)*.2,b=this.surf(E.s*.225,y);E.br.position.set(b.x,b.y,b.z+.025);E.br.rotation.set(-.35,E.s*.3,PI/2+E.s*p.brow*.5,'YXZ')}
  // brow>0 = angry, <0 = sad
  const op=max(p.talk,p.open??0),my=-.3-op*.03,c=this.surf(0,my);const w=.15+.03*abs(p.smile)-.03*op;
  this.mouth.visible=op>.1;this.mo.position.set(0,my,c.z-.025);this.mo.scale.set(w,.03+.13*op,.07);this.mo.rotation.x=this.K?.35:.45;
  this.tg.position.set(0,my-.075*op,c.z-.01-.02*op);this.tg.scale.set(w*.6,.05*op,.05);this.te.position.set(0,my+.085*op,c.z+.012);this.te.scale.set(w*.66,.022*op+.004,.03);
  const P=[],N=20;if(op>.1)for(let i=0;i<=N;i++){const a=i/N*2*PI,y=my+sin(a)*(.03+.13*op),q=this.surf(cos(a)*w,y);q.z+=.012;P.push(q)}
  else for(let i=0;i<=N;i++){const u=i/N*2-1,q=this.surf(u*w+(p.smirk??0)*.03,-.3+(u*u-.4)*.1*p.smile+(p.smirk??0)*u*.045);q.z+=.008;P.push(q)}
  this.lip.geometry.dispose();this.lip.geometry=new T.TubeGeometry(new T.CatmullRomCurve3(P),36,o.fem?.021:.016,8);
  this.tears.forEach((q,i)=>{q.visible=p.tears>0;const s=i%2?1:-1,u=(t*.75+i*.137*2.1)%1,y=lerp(-.06,-.62,u*u*.7+u*.3),k=this.surf(s*(.25-.03*u),y);q.position.set(k.x,k.y,k.z+.012);const r=.042*sin(min(1,u*5)*PI/2)*(1-u*.35)*p.tears;q.scale.set(r,r*1.45,r)});
  if(o.noBody)return;
  const ik=(A,B,l1,l2,bend)=>{const d=B.clone().sub(A);let L=d.length();if(L>l1+l2-.001){B=A.clone().add(d.multiplyScalar((l1+l2-.001)/L));L=l1+l2-.001}const a=(l1*l1-l2*l2+L*L)/(2*L),h=sqrt(max(0,l1*l1-a*a)),n=B.clone().sub(A).normalize(),q=bend.clone().addScaledVector(n,-bend.dot(n)).normalize();return[A.clone().addScaledVector(n,a).addScaledVector(q,h),B]};
  const mu=this.mus,ar=.075*(mu>1?1.6:1);
  for(const a of this.arms){const A=V(a.s*this.tw*.88,1.2,0),[J,B]=ik(A,V(...(a.s<0?p.L:p.R)),.36,.36,V(a.s,-.5,-.45));bone(a.a,A,J,ar);bone(a.b,J,B,ar*.86);a.j.position.copy(J);a.j.scale.setScalar(ar*.98);a.k.position.copy(A);a.k.scale.setScalar(ar*1.25);a.h.position.copy(B);a.h.scale.setScalar(ar*1.25);a.t.position.copy(B).add(V(-a.s*.07,.06,.03));a.t.scale.set(.03,.055,.03)}
  for(const l of this.legs){[l.a,l.b,l.j,l.f].forEach(m=>m.visible=p.legs);const A=V(l.s*.14,.66,0),[J,B]=ik(A,V(...(l.s<0?p.fl:p.fr)),.31,.31,V(0,0,1));bone(l.a,A,J,.1*(mu>1?1.2:1));bone(l.b,J,B,.09);l.j.position.copy(J);l.j.scale.setScalar(.095);l.f.position.copy(B).add(V(0,-.01,.06));l.f.scale.set(.1,.07,.17)}
 }}
const C={fra:new Fruit({fem:1,dress:1,cloth:0x9fd8e8,iris:0x2f7d4a,ph:.4}),fra2:new Fruit({fem:1,dress:1,cloth:0xf2b63c,iris:0x2f7d4a,ph:.4}),fio:new Fruit({cloth:0x2f6fd0,skin:0xc90f22,ph:1.3}),
 mam:new Fruit({fem:1,old:1,dress:1,cloth:0x7a4e8f,shawl:0xc9a7d8,skin:0xb8323f,brow:0xdddddd,ph:2}),kiw:new Fruit({kind:'kiwi',mus:1,bare:1,cloth:0x18181c,pant:0xc4224a,band:1,iris:0x3b8f2e,ph:.9}),
 kiS:new Fruit({kind:'kiwi',mus:1,suit:1,long:1,cloth:0x15161c,pant:0x15161c,shoe:0x080808,iris:0x3b8f2e,ph:.9}),bb:new Fruit({kind:'kiwi',noBody:1,scale:.62,hair:0xb98a4c,ph:.2}),kid:new Fruit({kind:'kiwi',scale:.62,cloth:0xffcf3a,pant:0x3a6fb0,hair:0xb98a4c,ph:.2}),
 you:new Fruit({fem:1,dress:1,cloth:0xe8e0d0,ph:2}),pap:new Fruit({kind:'kiwi',stache:1,beret:1,long:1,cloth:0x6a7a5a,ph:.6})};
for(const k in C)S.add(C[k].root);

// ---------- sets ----------
const sets={};const mk=n=>{const g=new T.Group();S.add(g);return sets[n]=g};
const room=(g,wall,floor,z=-1.9)=>{box(12,.2,12,mat(floor,{roughness:.45}),[0,-.1,0],g);box(12,8,.2,mat(wall,{roughness:.95}),[0,4,z],g);box(12,.22,.08,mat(0xffffff),[0,.11,z+.13],g)};
const windowAt=(g,x,y,z,w,h,sky=0x24395e)=>{box(w+.2,h+.2,.1,mat(0xf4f4f0),[x,y,z],g);mesh(new T.PlaneGeometry(w,h),glow(sky,.7),[x,y,z+.06],g);box(.06,h,.06,mat(0xf4f4f0),[x,y,z+.08],g);box(w,.06,.06,mat(0xf4f4f0),[x,y,z+.08],g)};
let drops;{const g=mk('hosp');room(g,0x8fc4c4,0xbfd3d6);windowAt(g,-1.0,2.75,-1.78,1.5,1.7);
 box(1.75,.35,3,mat(0xe8eef2),[0,.42,.0],g);box(1.7,.25,2.9,mat(0xffffff),[0,.68,.0],g,.1);box(1.9,1.5,.14,mat(0xc79a6b),[0,.95,-1.5],g,.08);const pl=box(1.3,.75,.3,mat(0xffffff,{roughness:.95}),[0,1.2,-1.2],g,.14);pl.rotation.x=-.25;
 box(1.8,.22,1.75,mat(0x5fa8d8,{roughness:.95}),[0,.86,.75],g,.1);const lg=mesh(sph,mat(0x5fa8d8,{roughness:.95}),[0,.88,.45],g,[.62,.27,1.0]);
 box(.9,.65,.12,mat(0x20262c),[1.55,3.0,-1.7],g);const n=60;g.ecg=[...Array(n)].map((_,i)=>mesh(lowS,glow(0x35ff7a,3),[1.18+i*.0125,3,-1.62],g,[.012,.012,.012]));
 drops=[...Array(45)].map(()=>mesh(lowS,mat(0xcfe6ff,{roughness:.1}),null,g));drops.forEach(d=>d.u=[rnd(),rnd(),.2+rnd()*.5])}
const bundle=new T.Group();S.add(bundle);{const m=mat(0xfff3d6,{roughness:1}),s=mesh(sph,m,[0,-.62,-.02],bundle,[.42,.6,.36]);const h=mesh(new T.SphereGeometry(1,40,24,0,2*PI,0,PI*.56),m,[0,.03,-.06],bundle,[.53,.53,.53]);h.rotation.x=-1.05;m.side=T.DoubleSide;mesh(new T.TorusGeometry(.45,.055,12,40),mat(0x8fd0e8,{roughness:1}),[0,-.36,.1],bundle).rotation.x=1.35}
{const g=mk('gym');room(g,0x23232e,0x2b2b33,-2.2);for(const [x,c]of[[-1.5,0xff2f7a],[1.5,0x25d0ff]]){box(.08,5,.08,glow(c,4),[x,2.6,-2.0],g)}
 const s=mesh(new T.PlaneGeometry(2.6,1.3),txt('GYM','#ffd23f'),[0,3.75,-2.02],g);s.castShadow=false;
 for(let r=0;r<2;r++){box(3.6,.08,.4,mat(0x555560,{metalness:.8,roughness:.4}),[0,.6+r*.7,-1.7],g);for(let i=0;i<5;i++)for(const d of[-.13,.13]){const c=mesh(cyl,mat(0x111114,{roughness:.4}),[-1.4+i*.7+d,.78+r*.7,-1.65],g,[.14,.12,.14]);c.rotation.z=PI/2}}}
const db=new T.Group();S.add(db);{mesh(cyl,mat(0xbbbbbb,{metalness:1,roughness:.25}),null,db,[.035,.5,.035]).rotation.z=PI/2;for(const s of[-1,1])for(const[k,r]of[[.24,.21],[.34,.16]])mesh(cyl,mat(0x17171a,{roughness:.35}),[s*k,0,0],db,[r,.1,r]).rotation.z=PI/2}
let rain;{const g=mk('street');mesh(new T.PlaneGeometry(40,60),new T.MeshStandardMaterial({color:0x1a1e2a,roughness:.22,metalness:.55}),[0,0,-10],g).rotation.x=-PI/2;
 for(let i=0;i<14;i++){const s=i%2?1:-1,z=-1-Math.floor(i/2)*3,h=6+rnd()*5,x=s*(3.1+rnd()*.5);box(2.4,h,2.7,mat([0x2b3047,0x3a2f45,0x27384a][i%3]),[x,h/2,z],g);for(let a=0;a<3;a++)for(let b=0;b<h/1.1-1;b++){const on=rnd()>.45;mesh(new T.PlaneGeometry(.45,.6),on?glow(0xffc46b,1.4):mat(0x10131c,{roughness:.2}),[x-s*1.215,1.3+b*1.1,z-.8+a*.8],g).rotation.y=-s*PI/2}}
 const sg=(t,c,x,y,z)=>{const q=mesh(new T.PlaneGeometry(2.4,1.2),txt(t,c),[x,y,z],g);q.castShadow=false;const r=mesh(new T.PlaneGeometry(2.0,3.4),txt(t,c),[x*.9,.02,z+2.6],g);r.rotation.x=-PI/2;r.material.opacity=.35;r.castShadow=false};sg('HÔTEL','#ff3d8b',-.75,4.5,-5);sg('BAR','#2fd6ff',1.15,3.6,-7);
 box(8,12,.5,mat(0x1c2136),[0,6,-22],g);
 const im=rain=new T.InstancedMesh(new T.BoxGeometry(.008,.34,.008),new T.MeshBasicMaterial({color:0xaecbff,transparent:true,opacity:.42}),650);im.u=[...Array(650)].map(()=>[rnd()*7-3.5,rnd(),rnd()*11-6,.9+rnd()*.5]);im.frustumCulled=false;g.add(im)}
const suit=new T.Group();S.add(suit);box(.75,.55,.24,mat(0x8a4f27,{roughness:.6}),[0,-.38,0],suit,.07);for(const x of[-.2,.2])box(.06,.57,.26,mat(0x4d2a12),[x,-.38,0],suit);mesh(new T.TorusGeometry(.1,.022,10,24,PI),mat(0x2f1a0c),[0,-.1,0],suit);
let door;{const g=mk('apt');box(12,.2,12,mat(0x8a5a3a,{roughness:.5}),[0,-.1,0],g);const w=mat(0xc98f6b,{roughness:.95});box(5,8,.2,w,[-3.45,4,-1.9],g,.01);box(5,8,.2,w,[3.45,4,-1.9],g,.01);box(2,4.6,.2,w,[0,5.45,-1.9],g,.01);
 const fr=mat(0xf6ead8);box(.14,3.2,.3,fr,[-.98,1.6,-1.85],g);box(.14,3.2,.3,fr,[.98,1.6,-1.85],g);box(2.1,.16,.3,fr,[0,3.2,-1.85],g);
 door=new T.Group();door.position.set(-.9,0,-1.88);g.add(door);const dm=mat(0x5d7f6b);box(1.8,3.1,.1,dm,[.9,1.57,0],door);for(const y of[.85,2.3])box(1.3,1.05,.06,mat(0x6f957f),[.9,y,.05],door);mesh(sph,mat(0xffd257,{metalness:1,roughness:.2}),[1.62,1.5,.12],door,[.08,.08,.08]);
 box(6,8,.1,mat(0x2a3350),[0,4,-5],g);box(6,.2,3,mat(0x4a4038),[0,-.11,-3.5],g);
 box(.8,1,.06,mat(0xffffff),[-1.75,2.9,-1.77],g);box(.66,.86,.07,mat(0x74b0c9),[-1.75,2.9,-1.76],g);
 mesh(cyl,mat(0x443322),[1.75,.9,-1.3],g,[.03,1.8,.03]);mesh(new T.CylinderGeometry(.22,.4,.5,28,1,true),new T.MeshStandardMaterial({color:0xffe2ac,emissive:0xffb35c,emissiveIntensity:1.3,side:2}),[1.75,2.0,-1.3],g);const ru=mesh(cyl,mat(0xb8453f,{roughness:1}),[0,.012,.2],g,[1.8,.02,1.5])}
const photo=new T.Group();S.add(photo);box(.5,.62,.02,mat(0xfffaf0),null,photo,.01);mesh(new T.PlaneGeometry(.42,.44),mat(0xb08a5c),[0,.05,.012],photo);for(const[x,c]of[[-.09,0xa33a2c],[.09,0x5a3a1c]])mesh(sph,mat(c),[x,.05,.014],photo,[.075,.1,.01]);
{const g=mk('past');mesh(new T.PlaneGeometry(30,20),glow(0x9fc6e8,.9),[0,6,-9],g);box(30,.2,20,mat(0x7aa04e),[0,-.1,0],g);for(let i=0;i<6;i++){const x=-4+i*1.7,z=-4-rnd()*2;mesh(cyl,mat(0x6a4a2a),[x,1,z],g,[.13,2,.13]);for(let k=0;k<4;k++)mesh(sph,mat(0x4f8a3a),[x+rnd()*.9-.45,2.3+rnd()*.9,z],g,[.75,.65,.7])}}
const roses=new T.Group();S.add(roses);mesh(new T.ConeGeometry(.2,.5,20,1,true),mat(0xfff0f3,{side:2}),[0,-.15,0],roses).rotation.x=PI;for(let i=0;i<9;i++)mesh(sph,mat(0xff4f7d,{roughness:.8}),[cos(i*2.4)*.035*i**.7*1.3,.13+.02*(i%3),sin(i*2.4)*.035*i**.7*1.3],roses,[.075,.075,.075]);

// ---------- direction ----------
const LT={hosp:[0xfff2e0,2.3,[2.5,6,5],0x9fd0ff,2.2,.5],gym:[0xffe0d0,1.5,[1,6,4],0xff3a8a,4,.22],street:[0xa9bdff,1.3,[2,7,5],0x4fc3ff,4,.25],apt:[0xffdcb0,2.1,[-2.5,6,5],0xffa860,2,.36],past:[0xfff0d0,3,[3,6,5],0xffffff,2,.6]};
const active=new Set();
function use(set){for(const k in sets)sets[k].visible=k===set;for(const k in C)C[k].root.visible=false;for(const o of[bundle,db,suit,photo,roses])o.visible=false;
 const[a,b,p,c,d,e]=LT[set];key.color.set(a);key.intensity=b;key.position.set(...p);rim.color.set(c);rim.intensity=d;rim.position.set(-3,4,-1.2);S.environmentIntensity=e;p1.intensity=p2.intensity=0;S.fog=set==='street'?new T.Fog(0x141a2e,7,26):null;S.background=new T.Color(set==='street'?0x141a2e:0x222222)}
const act=(k,p,t)=>{C[k].root.visible=true;C[k].pose(p,t)};
const look=(x,y,z,a,b,c)=>{cam.position.set(x,y,z);cam.lookAt(a,b,c);cam.updateMatrixWorld()};
const L=s=>TL.lines.filter(l=>l.scene===s);
const talk=(who,t)=>{let e=0;for(const l of TL.lines)if(l.who===who){const f=(t-l.t)*TL.fps,i=Math.floor(f);if(i>=0&&i<l.env.length)e=max(e,((l.env[i]??0)+(l.env[i+1]??0)+(l.env[i-1]??l.env[i]))/3)}return cl(e*1.15)};
const hosp=t=>{use('hosp');sets.hosp.ecg.forEach((m,i)=>{const u=i/60,k=(u*2)%1;m.position.y=3+(k>.4&&k<.45?.2:k>=.45&&k<.5?-.12:0);const a=(t*.6-u+10)%1;m.visible=a<.8});drops.forEach(d=>{const[a,b,c]=d.u;d.position.set(-1.7+a*1.4,3.55-((b+t*c)%1)*1.6,-1.7);d.scale.set(.012,.035,.008)})};
const crossed=t=>({L:[.17,1.0,.34],R:[-.17,1.06,.36]});
const SC=[
(t,u,s,e)=>{hosp(t);const b=L(0)[1].t,shock=ss(b+1.0,b+1.35,t);
 act('fra',{y:.2,z:-.75,legs:false,L:[-.2,.93,.36],R:[.2,.88,.38],hx:.22,hy:.12,lx:.1,ly:-.35,smile:1,lid:-.1,brow:-.35},t);C.fra.skirt.visible=false;
 bundle.visible=true;bundle.position.set(.02,1.42,-.18);bundle.scale.setScalar(.58);bundle.rotation.set(-.1,PI*.8,.5);
 act('fio',{x:1.28,z:-.15,ry:-.75+.3*shock,lean:.12*(1-shock),hx:.12*(1-shock),L:[-.35,lerp(.95,1.35,shock),.35],R:[.4,lerp(.75,1.4,shock),.3],smile:lerp(1,-.8,shock),open:shock*.75,eye:1+.22*shock,raise:shock,lid:lerp(-.2,-1,shock),brow:-.3,ly:-.3*(1-shock),lx:-.2},t);
 if(t<b)look(.45-u*.3,2.7,9.6-u*1.2,.45,1.72,-.4);else{const z=ss(b,b+1.6,t);look(.5,2.25,6.4-z*1.3,1.15,1.98,-.1)}},
(t,u)=>{hosp(t);const k=talk('fio',t);bundle.visible=true;bundle.position.set(0,1.72,.75);bundle.rotation.set(0,0,0);bundle.scale.setScalar(1);act('bb',{y:1.72,z:.75,smile:.9,eye:1.25,lid:-.6,ly:.12*sin(t*2),lx:.2*sin(t*1.6),raise:.4,hz:.08*sin(t*2.2)},t);
 const g=ss(.18,.3,u);act('fio',{y:.92,z:-.65,L:[-.62,1.75,.35],R:[.62,1.75,.35],talk:k,open:.45,smile:-1,eye:1.28,lid:-1,raise:1,brow:-.5,hx:.2,ly:-.3,hz:.05*sin(t*30)*k,x:.02*sin(t*41)*k},t);
 look(0,lerp(1.95,2.3,g),lerp(4.4,7.3,g),0,lerp(1.62,2.0,g),0)},
(t,u)=>{hosp(t);const k=talk('fra',t);act('fra',{y:.2,z:-.75,ry:.12,legs:false,L:[-.2,1.1,.42],R:[.2,1.12,.42],talk:k,smile:-1.1,brow:-.9,raise:.4,lid:.05,tears:1,hx:-.03,hz:.09*sin(t*2.4)},t);C.fra.skirt.visible=false;look(-.25+u*.2,2.35,5.0-u*.6,0,2.02,-.7)},
(t,u)=>{const b=L(3)[1].t-.06;if(t<b){hosp(t);act('fio',{x:1.7,z:.6,ry:-.15,R:[.13,1.38,.52],L:[-.1,1.0,.36],smile:-.7,brow:.75,lid:.3,lx:.55*sin(t*2.2),ly:.25,hz:.12},t);look(1.7,2.25,6.6-u*1.4,1.7,1.8,.6)}
 else{use('gym');const q=t-b,r=(1-cos(q*4.2))/2;p1.color.set(0xff2f7a);p1.position.set(-1.8,2.5,1);p1.intensity=14;p2.color.set(0x25d0ff);p2.position.set(1.8,2.3,1);p2.intensity=12;
  const h=[.62,lerp(.82,1.5,r),.42];act('kiw',{ry:-.12,R:h,L:[-.45,.88,.1],smile:.8,smirk:1,brow:.45,lid:.42,hy:.15,hz:-.09,raise:.2},t);db.visible=true;C.kiw.root.updateMatrixWorld();db.position.copy(C.kiw.root.localToWorld(V(h[0],h[1],h[2]+.04)));db.rotation.y=.3;look(.5-q*.2,1.35+q*.12,7.2-q*.35,.08,1.62,0)}},
(t,u,s)=>{use('street');p1.color.set(0xff3d8b);p1.position.set(-1.8,3,1);p1.intensity=16;p2.color.set(0x2fd6ff);p2.position.set(1.8,2.6,.5);p2.intensity=13;const q=t-s,z=-2.2+q*.62,w=q*5.2,st=k=>[k,.07+max(0,cos(w+(k>0?PI:0)))*.13,sin(w+(k>0?PI:0))*.24];
 act('fio',{z,y:abs(sin(w))*.03,lean:.07,hx:.2,ly:-.25,smile:-1,brow:-.85,lid:.35,tears:.8,fl:st(-.14),fr:st(.14),R:[.5,.68,.05],L:[-.4,.7,-sin(w)*.22],hz:.04*sin(w)},t);suit.visible=true;suit.position.set(.52,.72+abs(sin(w))*.03,z+.04);suit.rotation.set(.1*sin(w),PI/2-.25,0);
 const D=new T.Object3D();rain.u.forEach(([x,y,zz,v],i)=>{D.position.set(x,7*(1-((y+t*v)%1)),zz);D.updateMatrix();rain.setMatrixAt(i,D.matrix)});rain.instanceMatrix.needsUpdate=true;look(-.35+u*.3,1.35,z+7.2-u*.5,0,1.6,z)},
(t,u)=>{use('apt');p1.color.set(0xffa04d);p1.position.set(1.6,2.1,-.8);p1.intensity=9;door.rotation.y=0;const b=L(5)[1].t-.08;
 if(t<b){act('fra2',{x:-.42,ry:.28,R:[.4,.78,.32],hx:.15,hy:.3,ly:-.3,lx:.2,smile:.8,brow:-.4,lid:.05},t);act('kid',{x:.62,z:.28,ry:-.3,hx:-.16,hy:-.25,smile:1,eye:1.15,lid:-.6,L:[-.4,1.1,.2],y:abs(sin(t*5))*.06,R:[.5,1.3+.12*sin(t*9),.2]},t);look(0,1.95,8.4-u*1,.05,1.5,0)}
 else{const k=t-TL.knock,n=k>0&&k<.7?Math.exp(-((k%.23)*22)):0;door.rotation.y=-.03*n;act('fra2',{x:-.52,z:.75,ry:PI-.35,L:[-.4,.75,.1]},t);act('kid',{x:.58,z:.7,ry:PI+.35},t);look(.0+n*.02,2.1,8.6-(t-b)*.55,.0+n*.02,1.72,-1)}},
(t,u)=>{use('apt');door.rotation.y=-1.75;p1.color.set(0xffa04d);p1.position.set(1.2,2.4,.3);p1.intensity=7;const k=talk('mam',t);
 act('fio',{x:.62,z:-2.6,y:.12,ry:-.2,smile:-.8,brow:-.6,raise:.5,lid:-.1,lx:-.35,ly:-.2},t);const h=[.24,1.18,.56];act('mam',{x:-.12,z:-1.1,ry:.08,talk:k,R:h,L:[-.12,1.0,.45],smile:-.8,brow:-.8,lid:.15,tears:.6,hz:.05*sin(t*2)},t);
 photo.visible=true;C.mam.root.updateMatrixWorld();photo.position.copy(C.mam.root.localToWorld(V(.24,1.33,.66)));photo.rotation.set(-.1,.15+PI*0,.1);photo.scale.setScalar(.75);look(.35-u*.25,2.1,5.9-u*.9,.12,1.85,-1.4)},
(t,u)=>{use('past');const z=ss(L(7)[1].t-.12,L(7)[1].t+.22,t);act('you',{x:-.52,ry:.2,R:[.35,.95,.3],smile:1,lid:0,hz:-.07,bob:0},.8);act('pap',{x:.58,ry:-.15,L:[-.42,.95,.2],smile:1,lid:0,brow:-.2,hz:.06,bob:0},.8);const sh=max(0,.05*(1-(t-L(7)[1].t)*2.2))*z;look(lerp(0,.6,z)+sh*sin(t*70),1.9,lerp(8.6-u*.5,5.1-u*.5,z),lerp(.02,.6,z)+sh*sin(t*70),lerp(1.45,1.83,z)+sh*cos(t*83),0)},
(t,u)=>{use('apt');door.rotation.y=-1.75;p1.color.set(0xffa04d);p1.position.set(1.6,2.1,.6);p1.intensity=8;const k=talk('fio',t);
 act('fio',{x:-.5,y:-.32,ry:.62,fl:[-.16,.4,-.42],fr:[.16,.4,-.42],L:[-.02,.95,.62],R:[.34,.92,.56],talk:k,smile:-1,brow:-1,raise:.3,lid:.2,tears:1,hx:.05,hz:.08*sin(t*2.6)},t);
 act('kid',{x:.6,z:.3,ry:-.62,hx:-.14,smile:.9,brow:-.7,eye:1.12,lid:-.3,tears:.7,L:[-.5,1.2,.35],R:[.2,1.2,.45],hy:-.1},t);look(.3-u*.3,1.85,7.9-u*.9,.0,1.3,0)},
(t,u,s,e)=>{use('apt');p1.color.set(0xffa04d);p1.position.set(1.6,2.1,.6);p1.intensity=8;const l=L(9)[1],a=l.t+l.d*.55,b=l.t+l.d+.3,c=b+1.25,k=talk('fra',t);
 if(t<a){door.rotation.y=0;act('fra2',{ry:-.1,...crossed(t),talk:k,smile:-.5,brow:.7,lid:.35,hz:.07*sin(t*2),hx:-.05},t);look(.2,2.1,5.9-(t-s)*.4,0,1.8,0)}
 else if(t<c){const o=ss(b-.12,b+.3,t);door.rotation.y=-1.9*o;const h=[.32,1.12,.52];p2.color.set(0xffffff);p2.position.set(0,3.2,-.4);p2.intensity=12*o;act('kiS',{z:-3.3+1.2*ss(b+.05,b+.6,t),R:h,L:[-.45,.85,.1],smile:1,smirk:1,brow:.4,lid:.38,hz:-.1,hy:.08},t);roses.visible=true;C.kiS.root.updateMatrixWorld();roses.position.copy(C.kiS.root.localToWorld(V(.32,1.27,.56)));roses.rotation.z=-.25;const z=ss(b,c,t);look(0,2.0,lerp(6.6,4.5,z),0,1.78,-2)}
 else{const q=min(t,c+.55);act('fio',{y:0,z:.2,L:[-.6,1.72,.42],R:[.6,1.72,.42],open:.95,smile:-1,eye:1.3,lid:-1,raise:1,brow:-.6,hz:.03*sin(q*40)},q);look(0,2.1,lerp(6.2,4.7,ss(c,c+.45,t))-max(0,t-c-.5)*.12,0,1.86,0)}}];

// ---------- composite ----------
const cv=document.createElement('canvas');cv.width=W;cv.height=H;const x=cv.getContext('2d'),sm=document.createElement('canvas');sm.width=135;sm.height=240;const sx=sm.getContext('2d');
const COL={nar:'#ffe23d',fio:'#6fc3ff',fra:'#ff9ccb',mam:'#d9b3ff'};
function big(s,y,size,c,sc=1){x.save();x.translate(W/2,y);x.scale(sc,sc);x.font=`900 ${size}px Inter`;x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';x.lineWidth=size*.24;x.strokeStyle='#000';x.shadowColor='rgba(0,0,0,.5)';x.shadowBlur=18;x.strokeText(s,0,0);x.shadowBlur=0;x.fillStyle=c;x.fillText(s,0,0);x.restore()}
function subs(t){const l=TL.lines.find(l=>t>=l.t-.02&&t<l.t+l.d+.12);if(!l)return;
 // chunks of words, max ~15 chars
 const ch=[];let c=[],n=0;l.words.forEach(([a,w])=>{if(c.length&&n+w.length>15){ch.push(c);c=[];n=0}c.push([a,w]);n+=w.length+1});ch.push(c);
 let i=0;while(i<ch.length-1&&t>=ch[i+1][0][0])i++;c=ch[i];const size=92;x.font=`900 ${size}px Inter`;const W2=c.map(w=>x.measureText(w[1].toUpperCase()).width),sp=26,tot=W2.reduce((a,b)=>a+b,0)+sp*(c.length-1),k=min(1,960/tot),pop=1+.14*(1-ss(0,.12,t-c[0][0]));
 x.save();x.translate(W/2,1390);x.scale(k*pop,k*pop);x.textAlign='left';x.textBaseline='middle';x.lineJoin='round';x.font=`900 ${size}px Inter`;let X=-tot/2;c.forEach(([a,w],j)=>{const on=t>=a&&(j===c.length-1||t<c[j+1][0]);x.lineWidth=22;x.strokeStyle='#000';x.strokeText(w.toUpperCase(),X,0);x.fillStyle=on?COL[l.who]:'#fff';x.fillText(w.toUpperCase(),X,0);X+=W2[j]+sp});x.restore()}
window.frame=async(f,q=.93)=>{const t=f/TL.fps;let i=TL.scenes.findIndex(s=>t<s[1]);if(i<0)i=TL.scenes.length-1;const[s,e]=TL.scenes[i];C.fra.skirt.visible=true;SC[i](t,(t-s)/(e-s),s,e);
 // camera punch on booms
 for(const b of TL.booms){const d=t-b;if(d>0&&d<.35){const k=(1-d/.35)*.03;cam.position.x+=sin(t*90)*k;cam.position.y+=cos(t*77)*k}}
 R.render(S,cam);const l9=L(9)[1],fz=l9.t+l9.d+.3+1.25+.55,frozen=t>fz;
 x.filter=i===7?'sepia(.85) contrast(1.05)':frozen?'grayscale(1) contrast(1.15) brightness(.75)':'saturate(1.12) contrast(1.04)';x.drawImage(R.domElement,0,0);x.filter='none';
 sx.filter='blur(5px)';sx.drawImage(cv,0,0,135,240);x.globalCompositeOperation='screen';x.globalAlpha=.16;x.drawImage(sm,0,0,W,H);x.globalAlpha=1;x.globalCompositeOperation='source-over';
 const g=x.createRadialGradient(W/2,H*.45,H*.3,W/2,H*.45,H*.68);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,10,.55)');x.fillStyle=g;x.fillRect(0,0,W,H);
 if(i===7){x.strokeStyle='#f5ecd8';x.lineWidth=70;x.strokeRect(20,20,W-40,H-40)}
 if(i===0&&t<2.4)big('IL DÉCOUVRE',300,96,'#fff',1),big('SON BÉBÉ… 😱',415,96,'#ff4d6d',1);
 if(i===5&&t-s<2.4)big('3 ANS PLUS TARD',330,88,'#fff',lerp(1.25,1,ss(0,.2,t-s)));
 if(frozen){const p=lerp(1.6,1,ss(0,.18,t-fz));big('PARTIE 2 ?',430,150,'#ff4d6d',p);if(t>fz+.35){big('TU LUI PARDONNERAIS ?',1420,74,'#fff')}}
 for(const s2 of TL.scenes.slice(1)){const d=t-s2[0];if(d>=0&&d<.12){x.fillStyle=`rgba(255,255,255,${.55*(1-d/.12)})`;x.fillRect(0,0,W,H)}}
 subs(t);return cv.toDataURL('image/jpeg',q)};
document.fonts.load('900 20px Inter').then(()=>window.ready=true);
