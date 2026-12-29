s=open('scene.js').read()
def r(a,b,n=1):
    global s;assert s.count(a)>=1,a;s=s.replace(a,b,n)
# tag parts that Blender rebuilds in high quality
r("if(o.fem&&!o.old)[-1,1]","h.traverse(q=>{q.userData.skip=1});this.tears.forEach(q=>{q.userData.skip=0;q.userData.tear=1});\n  if(o.fem&&!o.old)[-1,1]")
r("pose(p,t){const o=this.o;p={","pose(p,t){const o=this.o;p=this.P={")
r("const bt=(t+","const bt=this.bt=(t+")
r("this.root.scale.setScalar(o.scale??1)}","this.root.scale.setScalar(o.scale??1);(this.arms??[]).forEach(a=>{a.h.userData.hand=a.s;a.t.userData.skip=1;a.h.userData.fore=a.b})}")
r("const mat=(c,o={})","const skipDim=1,mat=(c,o={})")
s=s[:s.index("window.frame=async")]
s+='''
R.render(S,cam);const ids=new Map(),geo=[],mats=[],gid=new Map(),mid=new Map(),objs=[];
const rn=(x,k=4)=>+x.toFixed(k);
function M(m){if(mid.has(m))return mid.get(m);const i=mats.length;mid.set(m,i);const o={c:m.color?m.color.toArray().map(x=>rn(x)):[1,1,1],r:m.roughness??1,m:m.metalness??0,a:m.opacity,basic:!!m.isMeshBasicMaterial,coat:m.clearcoat??0};if(m.emissive&&m.emissiveIntensity&&m.emissive.getHex())o.e=[...m.emissive.toArray().map(x=>rn(x)),m.emissiveIntensity];if(m.map)o.map=m.map.image.toDataURL('image/png');mats.push(o);return i}
function G(g){if(gid.has(g))return gid.get(g);const i=geo.length;gid.set(g,i);geo.push({p:[...g.attributes.position.array].map(x=>rn(x)),n:[...g.attributes.normal.array].map(x=>rn(x,3)),i:g.index?[...g.index.array]:null});return i}
const mat16=o=>o.matrixWorld.elements.map(x=>rn(x));
const names=new Map();for(const k in C)names.set(C[k].head,k);
const own=o=>{for(let q=o;q;q=q.parent)for(const k in C)if(C[k].root===q)return k;for(const k in sets){for(let q=o;q;q=q.parent)if(sets[k]===q)return 'set:'+k}return 'prop'};
window.ex=(f)=>{const t=f/TL.fps;let i=TL.scenes.findIndex(s=>t<s[1]);if(i<0)i=TL.scenes.length-1;const[s,e]=TL.scenes[i];C.fra.skirt.visible=true;SC[i](t,(t-s)/(e-s),s,e);
 for(const b of TL.booms){const d=t-b;if(d>0&&d<.35){const k=(1-d/.35)*.03;cam.position.x+=sin(t*90)*k;cam.position.y+=cos(t*77)*k}}
 S.updateMatrixWorld(true);cam.updateMatrixWorld(true);const F={s:i,o:{},h:{},cam:mat16(cam),L:[key,rim,p1,p2].map(l=>[...l.color.toArray(),l.intensity,...l.position.toArray()].map(x=>rn(x)))};
 const go=o=>{if(!o.visible)return;if(o.isMesh&&!o.userData.skip&&!o.isInstancedMesh){if(!ids.has(o)){ids.set(o,objs.length);objs.push({g:G(o.geometry),m:M(o.material),own:own(o),tear:o.userData.tear??0,hand:o.userData.hand??0})}
   const id=ids.get(o);F.o[id]=o.userData.fore?[...mat16(o),...mat16(o.userData.fore)]:mat16(o)}
  if(names.has(o)){const c=C[names.get(o)],p=c.P;F.h[names.get(o)]={m:mat16(o),smile:p.smile,smirk:p.smirk??0,op:max(p.talk,p.open??0),lid:p.lid,bt:rn(c.bt),brow:p.brow,raise:p.raise,lx:p.lx,ly:p.ly,eye:p.eye}}
  o.children.forEach(go)};go(S);return JSON.stringify(F,(k,v)=>typeof v==='number'?rn(v):v)};
window.fin=()=>JSON.stringify({geo,mats,objs,rain:rain.u,TL:{fps:TL.fps,scenes:TL.scenes,booms:TL.booms}});
// overlay: titles + words on transparent background, drawn exactly like the first version
window.ov=(f)=>{const t=f/TL.fps;let i=TL.scenes.findIndex(s=>t<s[1]);const s=TL.scenes[i][0];const l9=L(9)[1],fz=l9.t+l9.d+.3+1.25+.55,frozen=t>fz;x.clearRect(0,0,W,H);x.filter='none';
 if(i===0&&t<2.4)big('IL DÉCOUVRE',300,96,'#fff',1),big('SON BÉBÉ… 😱',415,96,'#ff4d6d',1);
 if(i===5&&t-s<2.4)big('3 ANS PLUS TARD',330,88,'#fff',lerp(1.25,1,ss(0,.2,t-s)));
 if(frozen){const p=lerp(1.6,1,ss(0,.18,t-fz));big('PARTIE 2 ?',430,150,'#ff4d6d',p);if(t>fz+.35)big('TU LUI PARDONNERAIS ?',1420,74,'#fff')}
 window.SY=i===1?1600:1390;subs(t);return cv.toDataURL('image/png')};
document.fonts.load('900 20px Inter').then(()=>window.ready=true);
'''
s=s.replace("x.translate(W/2,1390)","x.translate(W/2,window.SY??1390)")
open('exp.js','w').write(s)
