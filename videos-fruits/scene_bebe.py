import bpy,sys,time,numpy as np
from math import *
from mathutils import Vector,Matrix
# W,H,SPP,OUT,A (pose) are supplied by anim.py
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
rng=np.random.default_rng(3)
B=lambda p:(p[0],-p[2],p[1])   # (x, up, front) -> blender
def mat(n,col,rough=.5,sss=0,srad=(1,.3,.15),coat=0,sheen=0,metal=0,emit=0,bump=None,trans=0,alpha=1):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');i=b.inputs
    i['Base Color'].default_value=(*col,1);i['Roughness'].default_value=rough;i['Metallic'].default_value=metal
    i['Subsurface Weight'].default_value=sss;i['Subsurface Radius'].default_value=srad;i['Subsurface Scale'].default_value=.09
    i['Coat Weight'].default_value=coat;i['Coat Roughness'].default_value=.12;i['Sheen Weight'].default_value=sheen;i['Transmission Weight'].default_value=trans
    if emit:i['Emission Color'].default_value=(*col,1);i['Emission Strength'].default_value=emit
    if bump:
        N=m.node_tree.nodes;L=m.node_tree.links;t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bump[0];t.inputs['Detail'].default_value=6
        c=N.new('ShaderNodeTexCoord');L.new(c.outputs['Object'],t.inputs['Vector']);u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump[1];u.inputs['Distance'].default_value=.01
        L.new(t.outputs[0],u.inputs['Height']);L.new(u.outputs[0],i['Normal'])
    return m
def obj(name,v,f,m,par=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(x) for x in v],[],f);me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update();o=bpy.data.objects.new(name,me);C.objects.link(o);o.parent=par;return o
def sphere(nu=96,nv=64):
    v=[(0,1,0)];f=[]
    for j in range(1,nv):
        t=pi*j/nv
        for i in range(nu):a=2*pi*i/nu;v.append((sin(t)*cos(a),cos(t),sin(t)*sin(a)))
    v.append((0,-1,0));e=len(v)-1
    for i in range(nu):
        k=(i+1)%nu;f.append((0,1+k,1+i));f.append((e,1+(nv-2)*nu+i,1+(nv-2)*nu+k))
        for j in range(nv-2):f.append((1+j*nu+i,1+j*nu+k,1+(j+1)*nu+k,1+(j+1)*nu+i))
    return np.array(v),f
SV,SF=sphere();LV,LF=sphere(16,10)
def ell(c,r,m,par=None,rot=None,lo=False):
    V,F=(LV,LF) if lo else (SV,SF);v=V*np.array(r)
    if rot is not None:v=v@np.array(rot.to_3x3()).T
    v=v+np.array(c);return obj('e',[B(p) for p in v],F,m,par)
def tube(P,r,m,par=None):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=6;c.use_fill_caps=True;s=c.splines.new('NURBS');s.points.add(len(P)-1)
    for q,p,k in zip(s.points,P,r):q.co=(*B(p),1);q.radius=k
    s.use_endpoint_u=True;s.order_u=3;s.resolution_u=10;c.materials.append(m);o=bpy.data.objects.new('t',c);C.objects.link(o);o.parent=par;return o
def hairs(name,roots,dirs,L,r0,m,par,bend=.3):
    n=len(roots);h=bpy.data.hair_curves.new(name);k=5;h.add_curves([k]*n);t=np.linspace(0,1,k)[None,:,None]
    j=rng.normal(size=(n,1,3))*bend;L=np.asarray(L).reshape(-1,1,1);p=roots[:,None]+dirs[:,None]*t*L+j*t*t*L+np.array([0,-.35,0])*t*t*L
    p=np.stack([p[...,0],-p[...,2],p[...,1]],-1).reshape(-1,3).astype(np.float32);h.attributes['position'].data.foreach_set('vector',p.ravel())
    ra=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');ra.data.foreach_set('value',np.tile(r0*(1-.8*np.linspace(0,1,k)),n).astype(np.float32))
    h.materials.append(m);o=bpy.data.objects.new(name,h);C.objects.link(o);o.parent=par;return o
def hairmat(n,c1,c2):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=next(x for x in N if x.type=='BSDF_PRINCIPLED');i=N.new('ShaderNodeHairInfo');r=N.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1);L.new(i.outputs['Random'],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.45;return m
# ---- heads
def width(y,k):return 1+.02*y if k else .9+.2*y-.1*y*y
def warp(d,k,R):
    w=width(d[...,1],k)*R;return np.stack([d[...,0]*w,d[...,1]*R*(1 if k else 1.14),d[...,2]*w],-1)
def surf(x,y,k,R):
    ys=1 if k else 1.14;yy=y/ys/R;w=width(yy,k)*R;return np.array([x,y,sqrt(max(0,1-yy*yy-(x/w)**2))*w])
def fib(n):
    i=np.arange(n)+.5;y=1-2*i/n;a=i*2.399963;q=np.sqrt(1-y*y);return np.stack([np.cos(a)*q,y,np.sin(a)*q],-1)
white=mat('sclera',(.9,.9,.88),.15,.25,coat=1);shine=mat('shine',(1,1,1),.2,emit=3);black=mat('pupil',(.002,.002,.002),.05,coat=1);lash=mat('dark',(.018,.006,.004),.5)
cav=mat('cavity',(.10,.006,.008),.35,.2);tong=mat('tongue',(.75,.10,.12),.25,.5,coat=.4);teeth=mat('teeth',(.92,.9,.84),.18,.3,coat=.6)
def iris(c):
    m=mat('iris',c,.2,coat=1);N=m.node_tree.nodes;L=m.node_tree.links;t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=60;r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*[x*.35 for x in c],1);r.color_ramp.elements[1].color=(*[min(1,x*2.4) for x in c],1)
    L.new(t.outputs[0],r.inputs[0]);L.new(r.outputs[0],next(x for x in N if x.type=='BSDF_PRINCIPLED').inputs['Base Color']);return m
def head(k,R,skin,mouth,eye,look,lid,brow,irc,browm,par):
    n=5200 if k else 190;D=fib(n);P=warp(D,k,R);fz=(D[:,2]>0)&((((P[:,0]/R/.70)**2+((P[:,1]/R-.16)/.40)**2)<1)|(((P[:,0]/R/.42)**2+((P[:,1]/R+.46)/.27)**2)<1))
    V,F=sphere(420,300);v=warp(V,k,R)
    if not k:
        keep=~fz&(D[:,1]<.86);sd=P[keep];sn=D[keep];d=np.full(len(v),9.)
        for s in sd:d=np.minimum(d,((v-s)**2).sum(1))
        v=v-V*(.022*R*np.exp(-d/(.047*R)**2))[:,None]
    else:v=v*(1+.006*np.sin(V[:,0:1]*9+1)*np.sin(V[:,1:2]*7))
    h=obj('head',[B(p) for p in v],F,skin,par)
    c=surf(0,-.46*R,k,R);w,o=mouth
    if o==0:
        Q=[surf(u*w*R,(-.45+.085*u*u)*R,k,R)+np.array([0,0,.008*R]) for u in np.linspace(-1,1,13)];tube(Q,[(.012+.012*(1-u*u))*R for u in np.linspace(-1,1,13)],lash,par)
    else:
     cut=ell((0,-.46*R,c[2]-.02*R),(w*R,o*R,.26*R),cav,par);h.data.materials.append(cav)
     mo=h.modifiers.new('b','BOOLEAN');mo.object=cut;mo.operation='DIFFERENCE';mo.solver='EXACT';mo.material_mode='TRANSFER';cut.hide_render=True
     ring=[]
     for a in np.linspace(0,2*pi,41):
        q=surf(cos(a)*w*R*1.0,-.46*R+sin(a)*o*R*1.0,k,R);ring.append(q+np.array([0,0,-.006*R]))
     tube(ring,[.026*R]*41,skin,par)
    if o>.1:
        ell((0,-.46*R-o*R*.72,c[2]-.13*R),(w*R*.72,o*R*.5,.16*R),tong,par)
        ell((0,-.46*R+o*R*.92,c[2]-.10*R),(w*R*.70,o*R*.30,.10*R),teeth,par)
    for s in(-1,1):
        p=surf(s*.31*R,.17*R,k,R);p[2]-=.10*R;e=np.array([.265,.315,.23])*R*eye;ell(p,e,white,par)
        dr=Vector((look[0]-s*.03,look[1],1)).normalized();rot=Vector((0,0,1)).rotation_difference(dr).to_matrix().to_4x4()
        for rr,z,m in((.70,.80,irc),(.46,.93,black),(.14,1.03,shine)):
            q=np.array(rot.to_3x3()@Vector(((.19,.24,z-.05) if m is shine else (0,0,z))))*e;ell(p+q,(e[0]*rr,e[1]*rr*.92,e[2]*.13),m,par,rot)
        LVv=SV[SV[:,1]>=-1e-6];hv=[];idx={}
        for ii,x in enumerate(SV):
            if x[1]>=-.02:idx[ii]=len(hv);hv.append(x)
        hf=[tuple(idx[a] for a in f) for f in SF if all(a in idx for a in f)];M=np.array(Matrix.Rotation(lid,3,'X'));hv=np.array(hv)@M.T*e*1.075+p
        l=obj('lid',[B(x) for x in hv],hf,skin,par);sm=l.modifiers.new('s','SOLIDIFY');sm.thickness=.022*R;sm.offset=1
        Q=[]
        for u in np.linspace(-1,1,7):
            y=(.63+brow[0]*.12+.05*(1-u*u)+brow[1]*u*s*.10)*R;q=surf((s*.33+u*.17)*R,y,k,R);q[2]+=.035*R;Q.append(q)
        tube(Q,[.018*R,.042*R,.055*R,.058*R,.052*R,.036*R,.014*R],browm,par)
    return h
E_=lambda n,loc:(lambda o:(C.objects.link(o),setattr(o,'location',B(loc)),o)[2])(bpy.data.objects.new(n,None))
# ---- strawberry man
fr=E_('fraisio',(A['fx'],2.36+A['fy'],-.75));fr.rotation_euler=(A['fnod'],A['froll'],0)
red=mat('berry',(.62,.012,.018),.27,.35,(1,.12,.06),coat=.55);R=.78
N=red.node_tree.nodes;L=red.node_tree.links;tc=N.new('ShaderNodeTexCoord');sx=N.new('ShaderNodeSeparateXYZ');rp=N.new('ShaderNodeValToRGB');mr=N.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=-.9;mr.inputs['From Max'].default_value=.95
L.new(tc.outputs['Object'],sx.inputs[0]);L.new(sx.outputs['Z'],mr.inputs[0]);L.new(mr.outputs[0],rp.inputs[0]);bs=next(x for x in N if x.type=='BSDF_PRINCIPLED');L.new(rp.outputs[0],bs.inputs['Base Color'])
el=rp.color_ramp.elements;el[0].color=(.50,.004,.012,1);el[1].color=(.85,.16,.07,1);e=el.new(.72);e.color=(.68,.014,.02,1)
head(False,R,red,(A['mw'],A['mo']),1.10,(-.02+A['flx'],-.42),A['flid'],(1.2,-1.0),iris((.20,.085,.02)),lash,fr)
D=fib(190);P=warp(D,False,R);fz=(D[:,2]>0)&((((P[:,0]/R/.70)**2+((P[:,1]/R-.16)/.40)**2)<1)|(((P[:,0]/R/.42)**2+((P[:,1]/R+.46)/.27)**2)<1));seedm=mat('seed',(.85,.55,.12),.3,.2,coat=.5)
for p,d in zip(P[~fz&(D[:,1]<.86)],D[~fz&(D[:,1]<.86)]):
    dv=Vector(d);dn=(Vector((0,-1,0))-dv*dv.dot(Vector((0,-1,0)))).normalized();sd=dv.cross(dn);ro=Matrix((sd,dn,dv)).transposed().to_4x4();ell(p-d*.012*R,(.021*R,.036*R,.016*R),seedm,fr,ro,True)
leaf=mat('leaf',(.09,.30,.035),.42,.3,(.4,1,.1),coat=.2,bump=(18,.35))
for i in range(11):
    a=2*pi*i/11+rng.normal()*.08;Ln=.70+rng.random()*.22;v=[];f=[];nu,nv=22,9
    for u in np.linspace(0,1,nu):
        for w in np.linspace(-1,1,nv):
            th=.04+u*Ln;wd=.215*(sin(pi*min(1,u**.62))**.8)*(1-u*.25)+.02*(1-u);ph=a+w*wd/max(.16,sin(th));q=warp(np.array([sin(th)*cos(ph),cos(th),sin(th)*sin(ph)]),False,R)
            up=.035+.02*(i%2)+.05*abs(w)*u+.19*max(0,u-.55)**1.4*(1+.6*sin(i*2.1));v.append(q*(1+up/R))
    for x in range(nu-1):
        for y in range(nv-1):f.append((x*nv+y,x*nv+y+1,(x+1)*nv+y+1,(x+1)*nv+y))
    o=obj('leaf',[B(p) for p in v],f,leaf,fr);m=o.modifiers.new('s','SOLIDIFY');m.thickness=.012;o.modifiers.new('ss','SUBSURF').render_levels=1
tube([(0,R*1.1,0),(.01,R*1.24,0),(.05,R*1.36,.01),(.11,R*1.45,.02)],[.055,.042,.038,.046],leaf,fr)
# hands on cheeks (voxel-fused spheres)
skinh=mat('hand',(.66,.035,.03),.38,.35,(1,.15,.08),coat=.15);shirt=mat('shirt',(.035,.14,.48),.9,sheen=.6,bump=(140,.9));cuff=mat('cuff',(.75,.8,.88),.9,sheen=.5,bump=(140,.9))
for s in(-1,1):
    v=[];f=[]
    def blob(a,b,r1,r2,n=14):
        for t in np.linspace(0,1,n):
            c=np.array(a)*(1-t)+np.array(b)*t;r=r1*(1-t)+r2*t;k=len(v);v.extend([tuple(x) for x in LV*r+c]);f.extend([tuple(i+k for i in q) for q in LF])
    blob((s*.80,-.55,.34),(s*.76,-.30,.40),.105,.125)
    for j,(x,y,z) in enumerate([(.66,.02,.545),(.745,.06,.49),(.825,.045,.42),(.885,-.03,.33)]):blob((s*(.70+.045*j),-.27,.46-.045*j),(s*x,y,z),.052,.045)
    blob((s*.72,-.42,.45),(s*.565,-.25,.60),.055,.045)
    o=obj('hand',[B(p) for p in v],f,skinh,fr);m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.013;m.use_smooth_shade=True;q=o.modifiers.new('s','SMOOTH');q.iterations=9;q.factor=.6
    tube([(s*.80,-.52,.33),(s*.83,-.62,.30)],[.125,.13],cuff,fr);tube([(s*.83,-.60,.30),(s*.88,-.95,.14),(s*.72,-1.22,.02),(s*.35,-1.05,-.02)],[.125,.15,.165,.18],shirt,fr)
ell((0,-1.32,0),(.46,.55,.34),shirt,fr)
# ---- baby kiwi
ba=E_('baby',(0,1.02+A['by'],.42));ba.rotation_euler=(-.05,A['broll'],A['byaw']);r=.50
ks=mat('kiwi',(.20,.095,.032),.75,.15,(1,.5,.2),bump=(40,.4));hm=hairmat('fuzz',(.16,.075,.025),(.52,.30,.12));bm=mat('kbrow',(.05,.022,.01),.8)
head(True,r,ks,(.20,0),1.24,(A['blx'],A['bly']),A['blid'],(.55+A['bbrow'],-.5),iris((.17,.09,.03)),bm,ba)
D=fib(46000);D=D+rng.normal(size=D.shape)*.01;D/=np.linalg.norm(D,axis=1)[:,None];P=warp(D,True,r);x,y=P[:,0]/r,P[:,1]/r;fr_=D[:,2]>0
eyeb=np.minimum(((x-.31)/.36)**2+((y-.17)/.41)**2,((x+.31)/.36)**2+((y-.17)/.41)**2);mb=(x/.25)**2+((y+.42)/.10)**2
ok=~(fr_&((eyeb<1)|(mb<1)));near=np.where(fr_,np.clip((np.minimum(eyeb,mb)-1)/1.4,0,1),1);D,P,near=D[ok],P[ok],near[ok]
hairs('fuzz',P*.995,D+rng.normal(size=D.shape)*.28,(.022+.042*near)*(.7+.6*rng.random(len(P))),.0017,hm,ba)
tf=np.array([[rng.normal()*.05,1,rng.normal()*.05] for _ in range(420)]);tf/=np.linalg.norm(tf,axis=1)[:,None]
hairs('tuft',warp(tf,True,r),tf*np.array([5,1,5])+rng.normal(size=tf.shape)*.12,.07+.05*rng.random(420),.0022,hm,ba,.5)
blk=mat('blanket',(.86,.78,.66),.95,.1,sheen=1,bump=(95,1));wool=hairmat('wool',(.75,.66,.54),(.98,.93,.84))
# hood
v=[];f=[];nu,nv=160,60
for j in range(nv):
    for i in range(nu):
        a=2*pi*i/nu;t=(.30+.70*j/(nv-1));th=pi*(1-t)+0 ;th=pi-t*pi*.0-(pi*.60)*(1-j/(nv-1));rr=r*(1.20+.035*sin(a*5+1)*(1-j/nv)+.018*sin(a*11)*(1-j/nv));z=cos(pi-th)*-1
        v.append((sin(th)*cos(a)*rr,sin(th)*sin(a)*rr*1.02,cos(th)*rr+.03))
for j in range(nv-1):
    for i in range(nu):k=(i+1)%nu;f.append((j*nu+i,j*nu+k,(j+1)*nu+k,(j+1)*nu+i))
o=obj('hood',[B(p) for p in v],f,blk,ba);m=o.modifiers.new('s','SOLIDIFY');m.thickness=.045
rim=[np.array(v[i%nu]) for i in range(0,nu+1,4)];tube(rim,[.062]*len(rim),blk,ba)
def fuzzrim(path,rad,n):
    path=np.array(path);t=rng.random(n)*(len(path)-1);i=t.astype(int);p=path[i]+(path[i+1]-path[i])*(t-i)[:,None];tg=path[i+1]-path[i];tg/=np.linalg.norm(tg,axis=1)[:,None];q=rng.normal(size=(n,3));q-=tg*(q*tg).sum(1)[:,None];q/=np.linalg.norm(q,axis=1)[:,None];hairs('w',p+q*rad*.97,q+rng.normal(size=q.shape)*.5,.018+.02*rng.random(n),.0013,wool,ba)
fuzzrim(rim,.062,26000)
# swaddle
V,F=sphere(260,180);w=V*np.array([.62,.70,.50]);a=np.arctan2(V[:,2],V[:,0]);w*= (1+.020*np.sin(w[:,1]*26+w[:,0]*13)*np.clip(V[:,2]+.4,0,1)+.012*np.sin(w[:,1]*47-w[:,0]*21))[:,None]
obj('sw',[B(p+np.array([0,-.98,-.02])) for p in w],F,blk,ba)
for s,z in((1,.40),(-1,.44)):
    pth=[(s*.50,-.38,.16),(s*.33,-.50,z-.02),(s*.05,-.66,z+.05),(-s*.25,-.86,z+.04),(-s*.46,-1.1,z-.12)];tube(pth,[.07,.075,.07,.07,.06],blk,ba)
# ---- room
wall=mat('wall',(.12,.30,.32),.9,bump=(6,.1));obj('wall',[B(p) for p in((-6,-2,-3.6),(6,-2,-3.6),(6,7,-3.6),(-6,7,-3.6))],[(0,1,2,3)],wall,None,False)
def bx(c,s,m,bev=.03):
    v=[(c[0]+a*s[0]/2,c[1]+b*s[1]/2,c[2]+d*s[2]/2) for a in(-1,1) for b in(-1,1) for d in(-1,1)];o=obj('b',[B(p) for p in v],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,None,False);k=o.modifiers.new('b','BEVEL');k.width=bev;k.segments=3;return o
fm=mat('frame',(.8,.78,.72),.5);bx((-1.15,2.75,-3.5),(1.9,2.3,.08),mat('night',(.012,.03,.09),.1,emit=1.2))
for a in((-1.15,3.92,-3.44,2.1,.12),(-1.15,1.58,-3.44,2.1,.12),(-2.12,2.75,-3.44,.12,2.3),(-.18,2.75,-3.44,.12,2.3),(-1.15,2.75,-3.44,.07,2.3)):bx(a[:3],(a[3],a[4],.14),fm)
for _ in range(38):
    c=[(1,.55,.16),(1,.75,.4),(.3,.6,1),(1,.2,.3)][rng.integers(4)];ell((-2.05+rng.random()*1.8,1.7+rng.random()*1.5,-3.42),(.028,)*3,mat('l',c,emit=16),None,None,True)
ell((1.35,2.55,-2.9),(.30,.34,.30),mat('lamp',(1,.50,.18),emit=1.8));bx((1.35,1.1,-2.9),(1.1,1.3,.7),mat('wood',(.25,.11,.045),.45))
bed=mat('bed',(.20,.42,.62),.95,sheen=.8,bump=(80,.7));V,F=sphere(200,120);q=V*np.array([2.2,.62,1.5]);q[:,1]+=.035*np.sin(q[:,0]*5+q[:,2]*3)+.02*np.sin(q[:,0]*11-q[:,2]*6);obj('bed',[B(p+np.array([0,-.32,.5])) for p in q],F,bed)
# ---- light, camera
def area(p,t,s,e,c):
    l=bpy.data.lights.new('a','AREA');l.size=s;l.energy=e;l.color=c;o=bpy.data.objects.new('a',l);C.objects.link(o);o.location=B(p);o.rotation_euler=(Vector(B(t))-Vector(B(p))).to_track_quat('-Z','Y').to_euler()
area((-2.6,4.0,3.4),(0,1.5,0),1.6,210,(1,.80,.60));area((2.8,2.2,2.6),(0,1.4,0),2.2,45,(.55,.75,1));area((2.4,3.6,-2.6),(0,1.9,-.4),1.0,230,(.45,.75,1));area((-2.4,3.2,-2.4),(0,1.8,-.4),.8,130,(1,.5,.3))
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background') or S.world.node_tree.nodes.new('ShaderNodeBackground');bg.inputs[0].default_value=(.10,.14,.2,1);bg.inputs[1].default_value=.5
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);C.objects.link(cam);S.camera=cam;cam.location=B((.12,A['cy'],A['cz']));cam.rotation_euler=(Vector(B((0,A['ty'],0)))-cam.location).to_track_quat('-Z','Y').to_euler()
cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.lens=60;cd.dof.use_dof=True;cd.dof.focus_distance=A['cz']-.75;cd.dof.aperture_fstop=.9
r_=S.render;r_.engine='CYCLES';r_.resolution_x=W;r_.resolution_y=H;r_.filepath=OUT;r_.image_settings.file_format='JPEG';r_.image_settings.quality=98
c=S.cycles;c.device=DEVICE;c.seed=1;c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.sample_clamp_indirect=6
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.2
t=time.time();bpy.ops.render.render(write_still=True);print('RENDER %.1fs'%(time.time()-t))
