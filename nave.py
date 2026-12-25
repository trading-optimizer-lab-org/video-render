import bpy,math,random,sys,time,gpu
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:];eng,n0,n1,out=A[0],int(A[1]),int(A[2]),A[3]
D=bpy.data;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
import os;H=os.getcwd()+'/'
def mat(n,c,r=.6,m=0,e=0):
    M=D.materials.new(n);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    return M
def cube(nm,s,l,M,bev=.02,rx=0,rz=0,par=None):
    x,y,z=[a/2 for a in s];me=D.meshes.new(nm);me.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    o=D.objects.new(nm,me);me.materials.append(M);C.objects.link(o);o.location=l;o.rotation_euler=(rx,0,rz);o.parent=par
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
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
    cube('sg',(1.1,.05,.5),(x,-1.15,2.75),blk);cube('sp',(.06,.06,1.3),(x,-1.1,2.1),steel,0)
    cube('st',(.9,.02,.1),(x,-1.19,2.75),mat('g%d'%i,(.05,.8,.35),.5,0,5),0)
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
def upd(f):
    T=f/30
    for o,q,i,h,hero,ch,rz,j in P:
        x=(i-28)*1.85-8+j*(not hero)+V*T;y=0;z=1.58+h/2;rx=0;cx=(ch-8)*4
        if not hero and x>cx and cx>-3 and ch%2==0:
            k=(x-cx)/V;x=cx;s=min(k*3.3,5.6);y=-s;
            if s>.9:z=max(1.6-(s-.9)*.277,.75)+h/2;rx=.27*min(1,(s-.9)*2)*(s<5.2)
        o.location=(x,y,z);o.rotation_euler=(rx,0,rz)
    hx=P[28][0].location.x;cam.location=(hx+4.6-T*.25,-6.6+T*.15,4.3);d=Vector((hx-.9,.2,1.75))-cam.location;cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();cam.data.dof.focus_distance=(P[28][0].location-cam.location).length
c=D.cameras.new('c');c.lens=30;c.dof.use_dof=True;c.dof.aperture_fstop=1.6;cam=D.objects.new('c',c);C.objects.link(cam);S.camera=cam
W=D.worlds.new('w');S.world=W;W.use_nodes=True;nt=W.node_tree;e=nt.nodes.new('ShaderNodeTexEnvironment');e.image=D.images.load(H+'hdri.hdr');bg=nt.nodes.get('Background');bg.inputs[1].default_value=.55;nt.links.new(e.outputs[0],bg.inputs[0])
for x in(-14,0,14):
    l=D.lights.new('a','AREA');l.energy=1500;l.size=7;l.color=(1,.9,.76);o=D.objects.new('a',l);o.location=(x,-4,10);C.objects.link(o)
S.render.resolution_x,S.render.resolution_y=1920,1080;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.25
if eng=='E':
    S.render.engine='BLENDER_EEVEE';ee=S.eevee;ee.taa_render_samples=int(A[4]);ee.use_raytracing=A[5]=='1'
elif eng=='P':
    S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=int(A[4]);S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True
else:
    S.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;KD=os.environ.get('CDEV','CUDA');p.compute_device_type=KD;p.get_devices();[setattr(v,'use',v.type==KD)for v in p.devices];print('DEV',[(v.name,v.type)for v in p.devices]);S.cycles.device='GPU';S.cycles.samples=int(A[4]);S.cycles.use_denoising=True
S.render.resolution_percentage=int(os.environ.get('PCT','100'));S.render.use_persistent_data=True;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
try:print('GPU',gpu.platform.renderer_get(),gpu.platform.backend_type_get())
except Exception as x:print('GPU?',x)
bpy.ops.wm.save_as_mainfile(filepath=H+'nave.blend') if eng=='S' else None
print('OBJ',len(C.objects),flush=True)
for f in range(n0,n1,int(A[6])if len(A)>6 else 1):
    upd(f);S.render.filepath=H+out+'%04d.jpg'%f;a=time.time();bpy.ops.render.render(write_still=True);print('T',f,round(time.time()-a,2),flush=True)
