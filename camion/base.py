import bpy,bmesh,math,random,sys,os
from mathutils import Vector,Matrix,Euler
D=bpy.data;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;pi=math.pi
V=Vector;R=random.Random(7)
clamp=lambda x,a=0,b=1:max(a,min(b,x));ease=lambda x:(lambda t:t*t*(3-2*t))(clamp(x));lerp=lambda a,b,p:a+(b-a)*p
def mat(n,c,r=.55,m=0,e=0,a=1,bump=0,bs=30):
    M=D.materials.new(n);M.use_nodes=True;t=M.node_tree;b=t.nodes['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=(*c,1);I['Roughness'].default_value=r;I['Metallic'].default_value=m
    if e:I['Emission Color'].default_value=(*c,1);I['Emission Strength'].default_value=e
    if a<1:I['Alpha'].default_value=a;M.surface_render_method='BLENDED'
    if bump:
        N=t.nodes.new('ShaderNodeTexNoise');N.inputs['Scale'].default_value=bs;q=t.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=bump
        t.links.new(N.outputs[0],q.inputs['Height']);t.links.new(q.outputs[0],I['Normal'])
        # suciedad: varia el color
        mx=t.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(*[k*.72 for k in c],1);mx.inputs[2].default_value=(*[min(1,k*1.15)for k in c],1)
        N2=t.nodes.new('ShaderNodeTexNoise');N2.inputs['Scale'].default_value=bs/12;t.links.new(N2.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[0],I['Base Color'])
    return M
COL={}
def coll(n):
    if n not in COL:c=D.collections.new(n);S.collection.children.link(c);COL[n]=c
    return COL[n]
class B:
    def __init__(s):s.bm=bmesh.new();s.m=[]
    def _add(s,t,M,mx,smooth=False):
        if M not in s.m:s.m.append(M)
        k=s.m.index(M);t.transform(mx)
        for f in t.faces:f.material_index=k;f.smooth=smooth if smooth!='cil'else len(f.verts)==4
        me=D.meshes.new('t');t.to_mesh(me);t.free();s.bm.from_mesh(me);D.meshes.remove(me);return s
    def box(s,sz,l,M,bev=.02,rot=(0,0,0),seg=2):
        t=bmesh.new();bmesh.ops.create_cube(t,size=1);t.transform(Matrix.Diagonal((*sz,1)))
        if bev:bmesh.ops.bevel(t,geom=t.edges[:],offset=min(bev,min(sz)*.45),segments=seg,affect='EDGES',profile=.5)
        return s._add(t,M,Matrix.Translation(l)@Euler(rot).to_matrix().to_4x4(),seg>3)
    def cyl(s,r,h,l,M,rot=(0,0,0),seg=24,r2=None):
        t=bmesh.new();bmesh.ops.create_cone(t,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
        s._add(t,M,Matrix.Translation(l)@Euler(rot).to_matrix().to_4x4(),'cil'if seg>=16 else False);return s
    def sph(s,r,l,M,sc=(1,1,1),sub=2,noise=0,rnd=None):
        t=bmesh.new();bmesh.ops.create_icosphere(t,subdivisions=sub,radius=r)
        if noise:
            q=rnd or R
            for v in t.verts:v.co*=1+q.uniform(-noise,noise)
        return s._add(t,M,Matrix.Translation(l)@Matrix.Diagonal((*sc,1)),True)
    def prism(s,P,y0,y1,M):
        t=bmesh.new();a=[t.verts.new((x,y0,z))for x,z in P];b=[t.verts.new((x,y1,z))for x,z in P];n=len(P)
        t.faces.new(a);t.faces.new(b[::-1])
        for i in range(n):t.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
        bmesh.ops.recalc_face_normals(t,faces=t.faces[:]);return s._add(t,M,Matrix())
    def skin(s,P,y0,y1,th,M):
        for (a,b),(c,d) in zip(P,P[1:]):
            L=math.hypot(c-a,d-b);s.box((L+th*.7,y1-y0,th),((a+c)/2,(y0+y1)/2,(b+d)/2),M,0,(0,-math.atan2(d-b,c-a),0))
        return s
    def mesh(s,n):
        me=D.meshes.new(n);s.bm.to_mesh(me);s.bm.free()
        for m in s.m:me.materials.append(m)
        return me
    def obj(s,n,c,par=None,l=(0,0,0)):return inst(s.mesh(n),c,par,l,n)
def inst(me,c,par=None,l=(0,0,0),n='o'):
    o=D.objects.new(n,me);coll(c).objects.link(o);o.location=l;o.parent=par;return o
def empty(c,n='e',par=None,l=(0,0,0)):return inst(None,c,par,l,n)
# materiales
steel=mat('steel',(.36,.39,.43),.5,.35,bump=.05,bs=20);dsteel=mat('dsteel',(.13,.14,.16),.55,.3);chrome=mat('chrome',(.8,.82,.85),.12,1)
blk=mat('blk',(.012,.012,.014),.6);rub=mat('rub',(.02,.02,.022),.85);wht=mat('wht',(.80,.80,.78),.45);paint=mat('paint',(.02,.23,.30),.35,bump=.03,bs=8)
paint2=mat('paint2',(.012,.13,.18),.4);cut=mat('cut',(1,.20,.01),.45,e=.0);yel=mat('yel',(.95,.55,.02),.45);org=mat('org',(.95,.28,.02),.45);red=mat('red',(.72,.03,.02),.4)
glass=mat('glass',(.02,.04,.06),.08,.3);lampw=mat('lampw',(1,.95,.8),.4,e=6);lampr=mat('lampr',(.9,.01,.005),.4,e=.9);lampo=mat('lampo',(1,.45,.03),.4,e=6);lampb=mat('lampb',(.05,.2,1),.4,e=10)
rust=mat('rust',(.22,.15,.11),.9,0,bump=.25,bs=14);oil=mat('oil',(1,.55,.03),.3,e=.9);brass=mat('brass',(.85,.55,.16),.25,1)
asph=mat('asph',(.055,.057,.062),.9,bump=.3,bs=160);conc=mat('conc',(.42,.41,.39),.9,bump=.15,bs=60);grass=mat('grass',(.09,.20,.035),.95,bump=.6,bs=90);dirt=mat('dirt',(.20,.12,.065),1,bump=.8,bs=22)
line=mat('line',(.75,.73,.66),.8);wood=mat('wood',(.25,.13,.06),.7);leaf=mat('leaf',(.075,.17,.03),.9,bump=.5,bs=25);leaf2=mat('leaf2',(.28,.17,.03),.9,bump=.5,bs=25)
card=mat('card',(.48,.29,.14),.9,bump=.1);card2=mat('card2',(.60,.40,.21),.9);paper=mat('paper',(.78,.76,.70),.9);bagk=mat('bagk',(.018,.018,.022),.28,bump=.5,bs=9);bagw=mat('bagw',(.70,.71,.72),.35,bump=.4,bs=9)
pgreen=mat('pgreen',(.04,.33,.12),.2);pblue=mat('pblue',(.04,.20,.55),.25);pred=mat('pred',(.65,.05,.04),.35);ppink=mat('ppink',(.75,.2,.35),.5);food=mat('food',(.55,.35,.08),.8);bin1=mat('bin1',(.03,.16,.07),.5);bin2=mat('bin2',(.02,.10,.32),.5)
battm=mat('battm',(.95,.10,.01),.3,e=.1);batk=mat('batk',(.03,.03,.035),.35)
F1=mat('F1',(1,.40,.0),1,e=1.9);F2=mat('F2',(1,.10,.0),1,e=1.35);F3=mat('F3',(.75,.02,.0),1,e=1.0)
for m in(F1,F2,F3):m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1);m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0;smk=mat('smk',(.045,.042,.042),1);smk2=mat('smk2',(.16,.155,.15),1);water=mat('water',(.55,.75,.9),.1,e=.25,a=.6);gas=mat('gas',(.25,.75,1),.4,e=2.5)
floor=mat('floor',(.03,.05,.07),.6);floor.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.03,.055,.08,1);floor.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.9;txt=mat('txt',(1,1,1),.5,e=1.6);plate=mat('plate',(.012,.016,.022),.6);redon=mat('redon',(.9,.02,.01),.5,e=.5);grn=mat('grn',(.05,.8,.3),.5,e=1.2);off=mat('off',(.10,.11,.13),.8)
# luz y camara
W=D.worlds.new('w');S.world=W;W.use_nodes=True;nt=W.node_tree;bg=nt.nodes['Background'];tc=nt.nodes.new('ShaderNodeTexCoord');sx=nt.nodes.new('ShaderNodeSeparateXYZ');rp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'],sx.inputs[0]);nt.links.new(sx.outputs[2],rp.inputs[0]);nt.links.new(rp.outputs[0],bg.inputs[0]);rp.color_ramp.elements[1].position=.45
def light(k,n,c,loc,e,size=1,col=(1,1,1),rot=None):
    l=D.lights.new(n,k);l.energy=e;l.color=col
    if k=='SUN':l.angle=size
    elif k=='AREA':l.size=size
    else:l.shadow_soft_size=size
    o=D.objects.new(n,l);coll(c).objects.link(o);o.location=loc
    if rot:o.rotation_euler=rot
    else:o.rotation_euler=(V((0,0,1))-V(loc)).to_track_quat('-Z','Y').to_euler()
    return o
sun=light('SUN','sun','L_day',(0,0,20),4.2,.02,(1,.90,.76),(.75,.15,-.55))
key=light('AREA','key','L_st',(-5,-9,8),1700,1.3,(1,.93,.84));fill=light('AREA','fill','L_st',(9,-7,5),500,6,(.6,.78,1));rim=light('AREA','rim','L_st',(2,9,8),1300,6,(.55,.75,1))
fill.data.use_shadow=False;rim.data.use_shadow=False
flash=light('POINT','flash','FX',(0,0,3),0,1.2,(1,.5,.15))
ENV={'day':((.62,.76,.90),(.13,.33,.72),.85,4.2,(1,.90,.76)),'dusk':((1,.66,.38),(.16,.27,.52),.8,3.3,(1,.66,.40)),'studio':((.03,.055,.08),(.02,.035,.055),1,0,(1,1,1)),'night':((.03,.05,.11),(.008,.012,.035),1,.35,(.5,.65,1))}
def env(k):
    a,b,s,e,c=ENV[k];rp.color_ramp.elements[0].color=(*a,1);rp.color_ramp.elements[1].color=(*b,1);bg.inputs[1].default_value=s;sun.data.energy=e;sun.data.color=c
c_=D.cameras.new('c');c_.dof.use_dof=True;c_.clip_start=.02;c_.clip_end=600;cam=D.objects.new('c',c_);S.collection.objects.link(cam);S.camera=cam
def look(p,t,lens=35,f=4,shake=0,k=0):
    p=V(p);t=V(t)
    if shake:q=random.Random(k);t=t+V([q.uniform(-1,1)*shake for _ in'xyz'])
    cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();c_.lens=lens;c_.dof.aperture_fstop=f;c_.dof.focus_distance=(t-p).length
def cm(p,a,ta,b,tb,lens=35,f=4,**k):q=ease(p)*.6+p*.4;look(V(a).lerp(V(b),q),V(ta).lerp(V(tb),q),lens,f,**k)
def bar(o,a,b,r=None):
    a=V(a);b=V(b);d=b-a;o.location=a;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.scale=(r or o.scale[0],r or o.scale[1],max(d.length,1e-4))
# etiquetas: se anotan proyectadas a pantalla (1920x1080) y se dibujan en el montaje
TL=[]
def proj(w):
    q=cam.rotation_euler.to_matrix().transposed()@(V(w)-cam.location);k=c_.lens/36*1920/max(.05,-q.z);return 960+q.x*k,540-q.y*k
def tag(i,s,anchor,off,sz=1,show=1):
    if show<=.01:return
    a=proj(anchor);p=proj(V(anchor)+V(off));hw=len(s)*15*sz+34;hh=38*sz
    TL.append([s,round(a[0],1),round(a[1],1),round(clamp(p[0],hw+50,1870-hw),1),round(clamp(p[1],hh+50,1000-hh),1),sz,round(ease(show),3)])
def tags_off():TL.clear()
