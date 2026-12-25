import bpy,math,random,sys,time,gpu
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:];out,K0,KN=A[0],int(A[1]),int(A[2])
D=bpy.data;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
import os;H=os.getcwd()+'/'
def mat(n,c,r=.6,m=0,e=0):
    M=D.materials.new(n);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    return M
def cube(nm,s,l,M,bev=.02,rx=0,rz=0,par=None,seg=2):
    x,y,z=[a/2 for a in s];me=D.meshes.new(nm);me.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    o=D.objects.new(nm,me);me.materials.append(M);C.objects.link(o);o.location=l;o.rotation_euler=(rx,0,rz);o.parent=par
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg
    return o
steel=mat('steel',(.42,.46,.5),.35,.9);dark=mat('belt',(.018,.02,.024),.75);org=mat('org',(.85,.26,.03),.4);blue=mat('blue',(.03,.17,.30),.45);wht=mat('lab',(.85,.85,.82),.5);tape=mat('tape',(.50,.33,.15),.25);blk=mat('blk',(.01,.01,.01),.5);lamp=mat('lamp',(1,.93,.82),.5,0,14);red=mat('red',(1,.02,.01),.5,0,25);wall=mat('wall',(.20,.24,.28),.8);yel=mat('yel',(.9,.6,.03),.6)
def card(n,c):
    M=mat(n,c,.85);t=M.node_tree;N=t.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=35;b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.12;t.links.new(N.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal']);return M
cb=[card('c1',(.46,.27,.13)),card('c2',(.55,.35,.18)),card('c3',(.38,.21,.10)),card('c4',(.72,.70,.65))]
F=mat('floor',(.3,.3,.3),.5);t=F.node_tree;b=t.nodes['Principled BSDF'];tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.22,.22,.22);t.links.new(tc.outputs['Object'],mp.inputs[0])
for f,i,cs in(('cf_diff.jpg','Base Color','sRGB'),('cf_rough.jpg','Roughness','Non-Color')):
    I=t.nodes.new('ShaderNodeTexImage');I.image=D.images.load(H+f);I.image.colorspace_settings.name=cs;t.links.new(mp.outputs[0],I.inputs[0]);t.links.new(I.outputs[0],b.inputs[i])
cube('floor',(140,90,.1),(0,0,-.05),F,0);cube('w',(140,.3,14),(0,24,7),wall,0)
for x in range(-60,61,6):cube('p',(.35,.35,12),(x,14,6),steel);cube('tr',(.25,60,.5),(x,0,11.5),steel)
for x in range(-48,49,8):
    for y in(-6,3,12):cube('l',(4,.5,.1),(x,y,10.6),lamp,0)
for x in range(-60,61,3):cube('ln',(1.8,.14,.012),(x,-9,.003),yel,0)
R=random.Random(4)
for sx in range(-8,9):
    X=sx*6.2
    for z in(.3,2.4,4.5,6.6):
        cube('sh',(5.8,2,.1),(X,17,z),org)
        for k in range(4):
            if R.random()<.85:h=R.uniform(.7,1.7);cube('b',(1.15,1.4,h),(X-2.1+k*1.4,17,z+.05+h/2),R.choice(cb))
    for dx in(-2.95,2.95):cube('u',(.12,2,8.4),(X+dx,17,4.2),blue)
green=mat('green',(.05,.8,.35),.5,0,5)
CITY=['DENVER','ATLANTA','RENO','DALLAS','MIAMI','BOSTON','CHICAGO','SEATTLE','PHOENIX','TAMPA']
def text(t,l,z,M,rx=math.pi/2):
    c=D.curves.new('t','FONT');c.body=t;c.size=z;c.align_x='CENTER';c.align_y='CENTER';c.materials.append(M);o=D.objects.new('t',c);o.location=l;o.rotation_euler=(rx,0,0);C.objects.link(o);return o
def line(Y,act):
    cube('belt',(110,1.7,.16),(0,Y,1.5),dark)
    for s in(-1,1):cube('r',(110,.1,.34),(0,Y+s*.92,1.52),steel,.03);cube('r2',(110,.04,.08),(0,Y+s*.98,1.56),yel,0)
    for x in range(-54,55,3):
        for s in(-1,1):cube('leg',(.12,.12,1.4),(x,Y+s*.8,.7),steel)
line(0,1);line(7,0)
for i in range(-9,10):
    x=i*4
    cube('ch',(2,4.4,.08),(x,-3.05,.98),steel,.01,.27)
    for d in(-1,1):cube('g',(.07,4.4,.5),(x+d,-3.05,1.2),org,.02,.27)
    for sx in(-1.05,1.05):cube('ca',(.07,1.9,1.5),(x+sx,-6.2,.85),blue)
    cube('cb',(2.1,.07,1.5),(x,-7.1,.85),blue);cube('cf',(2.1,1.9,.08),(x,-6.2,.2),blue)
    for k in range(3):h=R.uniform(.35,.6);cube('b',(R.uniform(.5,.85),R.uniform(.5,.8),h),(x+R.uniform(-.45,.45),-6.2+R.uniform(-.4,.4),.3+k*.4+h/2),R.choice(cb),.015,0,R.uniform(-.5,.5))
    cube('sg',(1.7,.08,.62),(x,1.25,3.55),blk);cube('sp',(.08,.08,2.2),(x,1.33,2.45),steel,0)
    text(CITY[i%len(CITY)],(x,1.2,3.55),.3,green)
# tunel de escaneo
for x in(-7.6,-4.4):
    for s in(-1.45,1.45):cube('tp',(.28,.28,3.9),(x,s,1.95),org)
cube('tt',(3.6,3.3,.55),(-6,0,3.95),org,.05)
for s in(-1.42,1.42):cube('ts',(3.0,.12,1.2),(-6,s,2.85),blk)
for k in(-.9,0,.9):cube('rl',(.05,2.3,.05),(-6+k,0,3.62),red,0)
L=D.lights.new('rl','AREA');L.energy=260;L.color=(1,.03,.02);L.size=1.6;o=D.objects.new('rl',L);o.location=(-6,0,3.5);C.objects.link(o)
P=[]
for i in range(56):
    hero=i==28;w,d,h=(1.15,.85,.75)if hero else(R.uniform(.6,1.25),R.uniform(.5,1),R.uniform(.28,.8))
    o=cube('P%d'%i,(w,d,h),(0,0,0),cb[1]if hero else R.choice(cb),.018)
    if hero:cube('tp',(w*1.003,.11,h*1.004),(0,0,0),tape,0,par=o);HW,HD,HH=w,d,h;P.append((o,None,i,h,hero,1,0.,0.));continue
    cube('tp',(w*1.003,.11,h*1.004),(0,0,0),tape,0,par=o);q=cube('lb',(w*.42,d*.4,.006),(w*.2,-d*.24,h/2+.004),wht,0,par=o)
    for k in range(7):cube('bc',(.012+.008*(k%3),d*.16,.002),(w*.09+k*w*.035,-d*.24,h/2+.009),blk,0,par=o)
    P.append((o,q,i,h,hero,R.randrange(1,17),R.uniform(-.25,.25),R.uniform(-.2,.2)))
V=3.0
import bmesh
t0=time.time();print('BASE',flush=True);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def join(L,base,nm):
    V_=[];F_=[];K=[];ms=[]
    for o in L:
        ev=o.evaluated_get(dg);me=ev.to_mesh();M=o.data.materials[0]
        if M not in ms:ms.append(M)
        k=ms.index(M);n=len(V_);W_=base@ev.matrix_world
        V_+=[tuple(W_@v.co) for v in me.vertices]
        for p in me.polygons:F_.append([n+i for i in p.vertices]);K.append(k)
        ev.to_mesh_clear()
    me=D.meshes.new(nm);me.from_pydata(V_,[],F_);me.polygons.foreach_set('material_index',K);me.update()
    for m in ms:me.materials.append(m)
    return D.objects.new(nm,me)
mv={o for p in P for o in(p[0],*p[0].children)}
st=join([o for o in C.objects if o.type=='MESH' and o not in mv],Matrix(),'static')
NP=[(join([p[0],*p[0].children],p[0].matrix_world.inverted(),'p'),None,*p[2:])for p in P]
old=[o for o in C.objects if o.type=='MESH'];D.batch_remove(old);C.objects.link(st);[C.objects.link(p[0])for p in NP];P=NP
print('FUSION',round(time.time()-t0,1),flush=True)

clamp=lambda x:max(0,min(1,x));ease=lambda x:(lambda t:t*t*(3-2*t))(clamp(x))
def group(L,nm,base=None):
    bpy.context.view_layer.update();o=join(L,base or Matrix(),nm);D.batch_remove(L);return o
def fresh(fn):
    old=set(C.objects);fn();return [o for o in C.objects if o not in old]
hero=P[28][0]
# etiqueta suelta con codigo de barras
def lab():
    cube('lb',(.56,.40,.006),(0,0,0),wht,0)
    for k in range(17):cube('bc',(.008+.010*((k*7)%3),.13,.002),(-.21+k*.026,-.08,.004),blk,0)
    for k in range(3):cube('ln',(.30-.06*k,.018,.002),(-.09-.03*k,.14-.045*k,.004),blk,0)
    cube('sq',(.09,.09,.002),(.19,.12,.004),blk,0)
label=group(fresh(lab),'label');C.objects.link(label);LAB0=Vector((HW*.10,-HD*.06,HH/2+.006));label.parent=hero
# trabajadores
skin=[mat('sk%d'%i,c,.6)for i,c in enumerate([(.62,.38,.26),(.30,.16,.10),(.80,.56,.42)])]
vest=[mat('v0',(.95,.32,.02),.7),mat('v1',(.62,.85,.05),.7)];pant=mat('pant',(.03,.045,.08),.8);shirt=mat('shirt',(.10,.13,.18),.8);refl=mat('refl',(.8,.82,.85),.25,.6);cap=mat('cap',(.02,.10,.22),.5);boot=mat('boot',(.025,.02,.018),.6)
def body(v,k):
    cube('t',(.86,.50,1.15),(0,0,2.05),v,.2,seg=5);cube('s1',(.875,.515,.09),(0,0,1.82),refl,.03);cube('s2',(.875,.515,.09),(0,0,2.12),refl,.03)
    cube('hip',(.76,.46,.34),(0,0,1.42),pant,.13,seg=4);cube('nk',(.24,.24,.2),(0,0,2.68),k,.08,seg=3);cube('h',(.56,.54,.62),(0,0,3.03),k,.24,seg=6)
    cube('cp',(.60,.58,.24),(0,0,3.26),cap,.11,seg=4);cube('vi',(.44,.30,.05),(0,.36,3.19),cap,.02)
    for x in(-.12,.12):cube('e',(.06,.03,.09),(x,.265,3.05),blk,.012)
def arm(k):
    cube('u',(.23,.25,.62),(0,0,-.26),shirt,.1,seg=4);cube('f',(.19,.62,.20),(0,.24,-.52),shirt,.09,seg=4);cube('ha',(.19,.22,.19),(0,.60,-.52),k,.08,seg=4)
def leg():cube('l',(.31,.34,1.25),(0,0,-.62),pant,.12,seg=4);cube('b',(.32,.54,.22),(0,.07,-1.27),boot,.08,seg=4)
def me(o):m=o.data;D.objects.remove(o);return m
BM=[me(group(fresh(lambda:body(vest[i%2],skin[i%3])),'body'))for i in range(6)];AM=[me(group(fresh(lambda:arm(skin[i])),'arm'))for i in range(3)];LM=me(group(fresh(leg),'leg'))
WK=[]
def worker(x,y,rz,kind,i):
    e=D.objects.new('w',BM[i%6]);C.objects.link(e);e.location=(x,y,0);e.rotation_euler=(0,0,rz);q=[]
    for m,l in((AM[i%3],(-.53,0,2.5)),(AM[i%3],(.53,0,2.5)),(LM,(-.2,0,1.38)),(LM,(.2,0,1.38))):
        o=D.objects.new('p',m);C.objects.link(o);o.parent=e;o.location=l;q.append(o)
    cb_=None
    if kind=='carry':cb_=cube('cbx',(.8,.6,.5),(0,.78,2.02),cb[i%3],.02,par=e)
    WK.append((e,q,x,y,kind,i,cb_))
for i in range(-6,9):
    if i%3:worker(i*4+2,2.15,math.pi,'sort',i+6)
    if i%2==0:worker(i*4+.3,-8.35,0,'sort',i+7)
for i in range(6):worker(-20+i*9,4.6+.5*(i%2),(-math.pi/2 if i%2 else math.pi/2),'carry',i)
def people(T):
    for e,q,x,y,kind,i,_ in WK:
        ph=i*1.7
        if kind=='sort':
            a=math.sin(T*2.3+ph);q[0].rotation_euler=(.35+.35*a,0,0);q[1].rotation_euler=(.35-.30*math.sin(T*2.3+ph+.8),0,0);e.rotation_euler=(-.05-.05*a if abs(e.rotation_euler.z)<1 else .05+.05*a,0,(math.pi if y>0 else 0)+.22*math.sin(T*1.1+ph))
        else:
            d=-1 if i%2==0 else 1;e.location=(x+d*1.7*T,y,abs(math.sin(T*5+ph))*.05)
            for k,o in enumerate(q):o.rotation_euler=((.55,0,0)if k<2 else(.55*math.sin(T*5+ph+math.pi*k),0,0))
# desgaste y objetos pequenos
ex=fresh(lambda:[cube('m',(R.uniform(.3,1.6),R.uniform(.02,.05),.004),(R.uniform(-30,30),R.uniform(-9,9),.004),blk,0,rz=R.uniform(-.4,.4))for _ in range(70)]+[cube('pa',(R.uniform(.12,.4),R.uniform(.1,.3),.006),(R.uniform(-30,30),R.uniform(-8.5,8),.008),R.choice([wht,cb[0],cb[3]]),0,rz=R.uniform(0,3))for _ in range(60)]+[cube('bl',(.5,.5,1.1),(x,3.9,.55),yel,.08,seg=3)for x in range(-30,31,12)])
C.objects.link(group(ex,'detalle'))
NAVE=[o for o in C.objects if o.type in('MESH','FONT')]
# segunda nave: Atlanta
HX=400
def hall():
    cube('f',(260,260,.1),(HX,90,-.05),F,0)
    r=random.Random(9)
    for a in range(-15,16):
        for b in range(0,30):
            if a==0:continue
            for u in(-.62,.62):
                for v in(-.62,.62):
                    z=.25
                    for k in range(r.randint(2,5)):
                        h=r.uniform(.6,1.05);cube('b',(r.uniform(.95,1.2),r.uniform(.95,1.2),h),(HX+a*3.6+u,b*3.6+v,z+h/2),r.choice(cb),0,rz=r.uniform(-.1,.1));z+=h
            cube('pl',(2.6,2.6,.2),(HX+a*3.6,b*3.6,.12),tape,0)
    for a in range(-4,5):
        for b in range(0,12):cube('lm',(.5,5,.1),(HX+a*13,b*10,17),lamp,0)
    for a in(-52,52):
        for b in range(0,12):cube('col',(.7,.7,18),(HX+a*.52,b*10,9),steel,0)
_V,_F,_K,_M=[],[],[],[]
def raw(nm,s,l,M,bev=0,rx=0,rz=0,par=None):
    x,y,z=[a/2 for a in s];co,si=math.cos(rz),math.sin(rz);n=len(_V)
    for a,b,d in((-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)):_V.append((l[0]+a*co-b*si,l[1]+a*si+b*co,l[2]+d))
    if M not in _M:_M.append(M)
    for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):_F.append([n+i for i in q]);_K.append(_M.index(M))
_c=cube;cube=raw;hall();cube=_c
hm=D.meshes.new('hall');hm.from_pydata(_V,[],_F);[hm.materials.append(m)for m in _M];hm.polygons.foreach_set('material_index',_K);hm.update()
AT=[D.objects.new('hall',hm)];C.objects.link(AT[0]);w0=len(WK)
worker(HX,9,0,'carry',2);worker(HX+.6,26,math.pi,'carry',3)
for e,q,*_,c_ in WK[w0:]:AT+=[e,*q,c_]
ATW=WK[w0:];del WK[w0:]
# tercera escena: cien cajas
GX=800;dk=mat('dk',(.03,.04,.055),.35);on=mat('on',(.10,.75,.32),.5,0,.55);off=mat('offm',(.17,.18,.20),.8);one=mat('one',(1,.45,.05),.5,0,1.2)
gf=fresh(lambda:cube('gf',(200,200,.1),(GX,0,-.05),dk,0));bx=group(fresh(lambda:(cube('g',(1.1,.85,.75),(0,0,0),cb[1],.03),cube('g2',(1.104,.11,.754),(0,0,0),tape,0))),'gb');BMX=me(bx);GR=[]
for n in range(100):
    o=D.objects.new('g%d'%n,BMX);C.objects.link(o);o.location=(GX+(n%10-4.5)*1.6,(n//10-4.5)*1.45,.38);o.material_slots[0].link='OBJECT';o.material_slots[0].material=cb[1];GR.append(o)
OR=list(range(100));random.Random(3).shuffle(OR);OR.remove(44);OR.insert(0,44);GS=gf+GR
def ar(x,y,z,e,s,c=(1,.95,.88)):
    l=D.lights.new('a','AREA');l.energy=e;l.size=s;l.color=c;o=D.objects.new('a',l);o.location=(x,y,z);C.objects.link(o)
for x in(-14,0,14):ar(x,-4,10,1500,7,(1,.9,.76))
for y in(5,30,60):ar(HX,y,16,6000,14)
ar(GX-6,-4,12,2600,8);ar(GX+8,6,9,900,6,(.6,.8,1))
W=D.worlds.new('w');S.world=W;W.use_nodes=True;nt=W.node_tree;e=nt.nodes.new('ShaderNodeTexEnvironment');e.image=D.images.load(H+'hdri.hdr');bg=nt.nodes.get('Background');nt.links.new(e.outputs[0],bg.inputs[0])
c=D.cameras.new('c');c.dof.use_dof=True;cam=D.objects.new('c',c);C.objects.link(cam);S.camera=cam
def look(p,t,lens,f=2.8,foc=None):
    p=Vector(p);t=Vector(t);cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.dof.aperture_fstop=f;c.dof.focus_distance=((Vector(foc)if foc else t)-p).length
def belt(T):
    for o,_,i,h,he,ch,rz,j in P:
        x=(i-28)*1.85-8+j*(not he)+V*T;y=0;z=1.58+h/2;rx=0;cx=(ch-8)*4
        if not he and x>cx and cx>-3 and ch%2==0:
            k=(x-cx)/V;x=cx;s_=min(k*3.3,5.6);y=-s_
            if s_>.9:z=max(1.6-(s_-.9)*.277,.75)+h/2;rx=.27*min(1,(s_-.9)*2)*(s_<5.2)
        o.location=(x,y,z);o.rotation_euler=(rx,0,rz)
    people(T);return Vector(hero.location)
FPS=24;CUT=[0,3.0,5.6,8.3,13.5,17.6,28.5,39.3,50.0]
MODO={'luces':False}
def show(k):
    for L,n in((NAVE,0),(AT,1),(GS,2)):
        for o in L:o.hide_render=n!=k
    if MODO['luces']:
        for n,q in LUZ.items():
            for o in C.objects:
                if o.type=='LIGHT'and o.data.name in q:o.hide_render=n!=k
def upd(f):
    t=f/FPS;n=max(i for i in range(8)if t>=CUT[i]);u=t-CUT[n];d=CUT[n+1]-CUT[n];p=u/d
    show({5:1,6:2}.get(n,0));bg.inputs[1].default_value={5:.35,6:.22}.get(n,.55)
    label.hide_render=n in(5,6,7);label.location=LAB0;label.rotation_euler=(0,0,0)
    if n==0:h=belt(u-3.7);look(h+Vector((1.6+.5*p,-3.3+.3*p,.75)),h+Vector((0,0,.05)),38,1.6)
    if n==1:h=belt(u+.05);look(h+Vector((3.6-.5*u,-4.6,2.0)),h+Vector((-.5,.2,.35)),32,2)
    if n==2:h=belt(u+5);look((h.x+1-.6*u,-12.2+.5*u,7.4),(h.x+.4,-2.6,1.2),30,5.6)
    if n==3:h=belt(u+3);look(h+Vector((.25+.35*p,-1.55+.15*p,1.75-.3*p)),h+Vector((.08,-.02,.3)),42,2,h+LAB0)
    if n==4:
        h=belt(u+9);a=ease((u-.9)/1.2);b=max(0,u-2.0)
        label.rotation_euler=(-.9*a-1.6*b,.25*a+.9*b,.5*b);label.location=LAB0+Vector((-.9*b*b*.6-.05*a,-.35*b,.16*a+.75*b-.55*b*b))
        look(h+Vector((1.5-.4*p,-3.0,1.35)),h+Vector((-.15*p,0,.3)),40,2.2)
    if n==5:
        for e,q,x,y,kind,i,_ in ATW:
            s_=1 if i%2==0 else -1;e.location=(x,y+s_*1.5*u,abs(math.sin(u*5))*.05)
            for k,o in enumerate(q):o.rotation_euler=((.55,0,0)if k<2 else(.55*math.sin(u*5+math.pi*k),0,0))
        z=ease(p*1.05);look((HX+.3-4*z,-5-7*z,2.6+15.5*z),(HX,16+16*z,2.2),26,8)
    if n==6:
        g=int(39*ease((u-.5)/2.8));fall=u-6.3
        for r,k in enumerate(OR):
            o=GR[k];m=cb[1];z=.38
            if r<g:m=on;z+=.55*ease((u-.5-2.8*r/39)/.5)
            if fall>0 and r>0:
                q=ease((fall-.5*r/39)/.45)if r<39 else 0;z=.38+(.55 if r<39 else 0)*(1-q)
                if r>=39 or q>.5:m=off
            if fall>.6 and r==0:m=one;z=.93+.25*ease((fall-.6)/.6)
            if o.material_slots[0].material!=m:o.material_slots[0].material=m
            o.location.z=z
        z=ease(p);look((GX+1.5-3*z,-19+1.5*z,15.5-1.2*z),(GX,-.6,0),36,11)
    if n==7:h=belt(u+2);q=ease((u-1)/7);look(h+Vector((2.0+3.2*q,-3.4-3.6*q,1.0+2.9*q)),h+Vector((-.4*q,.6*q,.1+.7*q)),36-6*q,2)
S.render.resolution_x,S.render.resolution_y=1920,1080;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.25
S.render.engine='BLENDER_EEVEE';ee=S.eevee;ee.taa_render_samples=int(os.environ.get('SPP','16'));ee.use_raytracing=True
S.render.resolution_percentage=int(os.environ.get('PCT','100'));S.render.use_persistent_data=True;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
total=int(CUT[-1]*FPS);fr=[int(x)for x in A[3].split(',')]if len(A)>3 else range(K0,total,KN)
os.makedirs(out,exist_ok=True);print('OBJ',len(C.objects),'FR',len(fr),round(time.time()-t0,1),flush=True)
LUZ={0:['a','a.001','a.002','rl'],1:['a.003','a.004','a.005'],2:['a.006','a.007']}
def sombras(q):
    lu=[o for o in C.objects if o.type=='LIGHT'];MODO['luces']='luces'in q
    for o in lu:o.hide_render=False;o.data.shadow_maximum_resolution=.01 if 'limite'in q else .001
    for m in D.materials:m.use_transparent_shadow='opaca'not in q
    S.world.use_sun_shadow='sol'not in q;ee.shadow_step_count=3 if 'pasos'in q else 6
    ee.taa_render_samples=8 if 'm8'in q else 16;ee.ray_tracing_options.resolution_scale='4'if 'm8'in q else '2';ee.shadow_resolution_scale=.5 if 'media'in q else 1
if os.environ.get('SOMBRAS'):sombras(os.environ['SOMBRAS'].split('+'))
# PERFIL="base,luces,luces+opaca": mide cada variante y guarda las imagenes
if os.environ.get('PERFIL'):
    for nm in os.environ['PERFIL'].split(','):
        sombras(nm.split('+'));upd(fr[0]);S.render.filepath=H+out+'/x.jpg';bpy.ops.render.render(write_still=True)
        for f in fr:
            upd(f);S.render.filepath=H+out+'/%s_%05d.jpg'%(nm,f);t1=time.time();bpy.ops.render.render(write_still=True);print('P',nm,f,round(time.time()-t1,3),flush=True)
    sys.exit(0)
# VIDEO="0:60,60:120": entrega cada tramo como un MP4
if os.environ.get('VIDEO'):
    I=S.render.image_settings;I.media_type='VIDEO';I.file_format='FFMPEG'
    F=S.render.ffmpeg;F.format='MPEG4';F.codec='H264';F.constant_rate_factor='PERC_LOSSLESS';F.ffmpeg_preset='GOOD';F.gopsize=24;F.audio_codec='NONE'
    S.render.fps=FPS;S.render.use_file_extension=False
    tv=[time.time()]
    def pre(sc,*_):upd(sc.frame_current)
    def post(sc,*_):print('T',sc.frame_current,round(time.time()-tv[0],2),flush=True);tv[0]=time.time()
    bpy.app.handlers.frame_change_pre.append(pre);bpy.app.handlers.render_post.append(post)
    for q in os.environ['VIDEO'].split(','):
        a,b=map(int,q.split(':'));S.frame_start=a;S.frame_end=b-1;S.render.filepath=H+out+'/%05d.mp4'%a;bpy.ops.render.render(animation=True)
    sys.exit(0)
# comparativa de ajustes: CFG="nombre:muestras:rayos:escala_rayos:sombras:porcentaje,..."
if os.environ.get('CFG'):
    for q in os.environ['CFG'].split(','):
        nm,sp,rt,rs_,sh,pc=q.split(':');ee.taa_render_samples=int(sp);ee.use_raytracing=rt=='1';ee.ray_tracing_options.resolution_scale=rs_;ee.shadow_resolution_scale=float(sh);S.render.resolution_percentage=int(pc)
        upd(fr[0]);S.render.filepath=H+out+'/x.jpg';bpy.ops.render.render(write_still=True)
        for f in fr:
            upd(f);S.render.filepath=H+out+'/%s_%05d.jpg'%(nm,f);a=time.time();bpy.ops.render.render(write_still=True);print('C',nm,f,round(time.time()-a,2),flush=True)
    sys.exit(0)
for f in fr:
    upd(f);S.render.filepath=H+out+'/%05d.jpg'%f;a=time.time();bpy.ops.render.render(write_still=True);print('T',f,round(time.time()-a,2),flush=True)
