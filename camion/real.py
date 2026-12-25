# Capa realista: misma animacion, con modelos, texturas, cielos y fuego de verdad. Uso: blender -b -P real.py -- <activos> <salida> <fotogramas>
import sys,os,time,json,math,glob,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import escena,planos,mundo;from escena import *
import numpy as np
AR=sys.argv[sys.argv.index('--')+1:];PH=AR[0]+'/ph';VD=AR[0]+'/vdb';OUT=os.path.abspath(AR[1]);os.makedirs(OUT,exist_ok=True)
def aviso(*a):print('AVISO',*a,flush=True)
# ---------- modelos
def carga(p,M=Matrix(),alto=None,ancho=None,quita=None):
    """importa un glb/gltf y lo deja en una sola malla"""
    A=set(D.objects);bpy.ops.import_scene.gltf(filepath=p);N=[o for o in D.objects if o not in A];bpy.context.view_layer.update()
    L=[o for o in N if o.type=='MESH' and not(quita and quita(o.name))];T_=[(o,o.matrix_world.copy())for o in L];ms=[]
    for o,m in T_:me=o.data.copy();me.transform(M@m);ms.append(me)
    for o in N:D.objects.remove(o)
    ob=[D.objects.new('j',m)for m in ms]
    for o in ob:S.collection.objects.link(o)
    if len(ob)>1:
        with bpy.context.temp_override(active_object=ob[0],object=ob[0],selected_objects=ob,selected_editable_objects=ob):bpy.ops.object.join()
    me=ob[0].data;D.objects.remove(ob[0])
    v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);lo,hi=v.min(0),v.max(0);k=1
    if alto:k=alto/(hi[2]-lo[2])
    if ancho:k=ancho/(hi[0]-lo[0])
    me.transform(Matrix.Scale(k,4)@Matrix.Translation((0,0,-lo[2])if alto or ancho else(0,0,0)));return me
RZ=Matrix.Rotation(pi/2,4,'Z')
def pon(viejas,nueva):
    n=0
    for o in D.objects:
        if o.type=='MESH' and o.data in viejas:o.data=nueva;n+=1
    return n
def img(n,c):
    i=D.images.load(PH+'/'+n,check_existing=True)
    if not c:i.colorspace_settings.name='Non-Color'
    return i
def base(M):
    t=M.node_tree;return t,next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED').inputs
def mezcla(t,f,a,b,modo='MIX'):   # f, a, b: valor o salida
    x=t.nodes.new('ShaderNodeMixRGB');x.blend_type=modo
    for s,v in zip(x.inputs,(f,a,b)):
        if hasattr(v,'is_output'):t.links.new(v,s)
        elif s.type=='RGBA':s.default_value=(*v,1)if hasattr(v,'__len__')and len(v)==3 else v if hasattr(v,'__len__')else(v,v,v,1)
        else:s.default_value=v
    return x.outputs[0]
def ent(t,s):   # lo que alimenta una entrada: enlace o valor
    return s.links[0].from_socket if s.links else tuple(s.default_value)if s.type=='RGBA'else s.default_value
def pega(t,o,s):
    for l in list(s.links):t.links.remove(l)
    t.links.new(o,s)
def tex(M,n,tam,mundo_=True,tinte=None,rel=1,osc=1):
    t,I=base(M);N=t.nodes.new;q=N('ShaderNodeNewGeometry').outputs['Position']if mundo_ else N('ShaderNodeTexCoord').outputs['Object']
    mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/tam,)*3;t.links.new(q,mp.inputs[0])
    def T_(s,c):
        x=N('ShaderNodeTexImage');x.image=img(n+s,c);x.projection='BOX';x.projection_blend=.25;t.links.new(mp.outputs[0],x.inputs[0]);return x.outputs[0]
    d=T_('_d.jpg',1);gr=N('ShaderNodeTexNoise');gr.inputs['Scale'].default_value=.35;gr.inputs['Detail'].default_value=6;t.links.new(q,gr.inputs['Vector'])
    r=N('ShaderNodeMapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=.72*osc;r.inputs[4].default_value=1.05*osc;t.links.new(gr.outputs[0],r.inputs[0])
    d=mezcla(t,1,d,r.outputs[0],'MULTIPLY')
    if tinte:d=mezcla(t,1,d,tinte,'MULTIPLY')
    pega(t,d,I['Base Color']);pega(t,T_('_r.jpg',0),I['Roughness']);nm=N('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=rel;t.links.new(T_('_n.jpg',0),nm.inputs['Color']);pega(t,nm.outputs[0],I['Normal'])
def mugre(M,k=1,c=(.085,.062,.042),alto=2.6,rug=.85,fijo=False):   # polvo, churretes verticales y rincones sucios
    if M.get('mugre'):return
    M['mugre']=1;t,I=base(M);N=t.nodes.new;L=t.links.new;tc_=N('ShaderNodeTexCoord');tc_.object=T.root;p=N('ShaderNodeNewGeometry').outputs['Position']if fijo else tc_.outputs['Object']   # fijo al camion, no resbala
    def ruido(e,det=8,ro=.62):
        mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=e;L(p,mp.inputs[0]);n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=ro;L(mp.outputs[0],n.inputs['Vector']);return n.outputs[0]
    def mat_(op,*a):
        x=N('ShaderNodeMath');x.operation=op
        for s,v in zip(x.inputs,a):
            if hasattr(v,'is_output'):L(v,s)
            else:s.default_value=v
        return x.outputs[0]
    z=N('ShaderNodeSeparateXYZ');L(p,z.inputs[0]);baja=mat_('MULTIPLY_ADD',z.outputs[2],-1/alto,1);baja=mat_('MAXIMUM',baja,0)
    ch=mat_('MULTIPLY_ADD',ruido((9,9,.55)),2.6,-1.25);ma=mat_('MULTIPLY_ADD',ruido((1.7,1.7,1.7)),2.2,-1.0)
    ao=N('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.22;rin=mat_('SUBTRACT',1,ao.outputs['AO'])
    f=mat_('ADD',mat_('MULTIPLY',mat_('MAXIMUM',ch,0),.42),mat_('MULTIPLY',mat_('MAXIMUM',ma,0),.35));f=mat_('ADD',f,mat_('MULTIPLY',baja,.45));f=mat_('ADD',f,mat_('MULTIPLY',rin,.55))
    x=N('ShaderNodeMath');x.operation='MULTIPLY';x.use_clamp=True;L(f,x.inputs[0]);x.inputs[1].default_value=k;f=mat_('MINIMUM',x.outputs[0],.88)
    pega(t,mezcla(t,f,ent(t,I['Base Color']),c),I['Base Color']);r=ent(t,I['Roughness']);pega(t,mezcla(t,f,r,rug),I['Roughness'])
    if not I['Normal'].links:
        b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.12;b.inputs['Distance'].default_value=.02;L(ruido((3,3,3),4),b.inputs['Height']);L(b.outputs[0],I['Normal'])
m_=D.materials
def prueba(n,f):
    try:f()
    except Exception as e:import traceback;aviso(n,traceback.format_exc()[-420:])
def suelos():
    tex(m_['asph'],'asphalt_02',3.2,osc=.62);tex(m_['conc'],'concrete_pavement',2.6);tex(m_['grass'],'leafy_grass',2.2,tinte=(.75,.9,.5));tex(m_['floor'],'concrete_floor_worn_001',3.5,osc=.8)
    base(m_['floor'])[1]['Emission Strength'].default_value=0;mugre(m_['line'],.9,(.06,.06,.06),50)
prueba('suelos',suelos)
def casas():
    H=[carga(PH+'/%s.glb'%n,ancho=w)for n,w in(('family-house',13.2),('bungalow',12.6),('victorian-house',10.5))]
    for me in H:
        y=min(v.co.y for v in me.vertices);me.transform(Matrix.Translation((0,-5.4-y,0)))
    for me in H:
        for x in me.materials:
            if x and not any(z in x.name for z in('Glass','Brass')):mugre(x,.42,(.16,.14,.11),3.5,fijo=True)
    pru=[(k,o)for k,o in enumerate(mundo.HM)]
    for k,o in pru:pon([o],H[k%3])
    for o in list(D.objects):
        if o.type=='MESH' and o.data==mundo.GAR:o.location.z=-90
prueba('casas',casas)
def arboles():
    H=[carga(PH+'/%s.glb'%n,alto=a)for n,a in(('oak-tree',7.6),('autumn-maple',6.6),('birch-tree',8.2))]
    for a,b_ in zip(mundo.TR,H):
        pon([a],b_)
        for x in b_.materials:
            if x and('Lea'in x.name or'leaf'in x.name.lower()):
                t,I=base(x);h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=1.0 if b_==H[1]else .78;h.inputs['Value'].default_value=.62 if b_==H[1]else .8;o_=ent(t,I['Base Color'])
                if hasattr(o_,'is_output'):t.links.new(o_,h.inputs['Color']);pega(t,h.outputs[0],I['Base Color'])
                I['Roughness'].default_value=.6
prueba('arboles',arboles)
def coches():
    H=[carga(PH+'/%s.glb'%n,RZ)for n in('executive-sedan','luxury-suv','hot-hatchback','sport-sedan')]
    for i,a in enumerate(mundo.CM):pon([a],H[[0,1,2,1,3][i]])
prueba('coches',coches)
def emergencias():
    X='../extra/';f_=carga(PH+'/'+X+'fire-engine.glb',RZ);mundo.FE.data=f_;planos.pc.data=carga(PH+'/'+X+'police-suv.glb',RZ)
    for y in f_.materials:
        if y and'Glass'not in y.name:mugre(y,.3,fijo=True)
    k=carga(PH+'/'+X+'bulldozer.glb',RZ,alto=4.4)
    for o in list(COL['COMPAC'].objects):
        if o.type=='MESH':o.scale=(0,0,0)
    o=D.objects.new('bull',k);COL['COMPAC'].objects.link(o);o.parent=mundo.CMP
prueba('emergencias',emergencias)
# ---------- camion: cabina, chasis y ruedas del modelo; caja y mecanismo nuestros
def camion_():
    me=carga(PH+'/truck.glb',Matrix.Translation((3.5,0,0))@RZ,quita=lambda n:not(n.startswith('Body')or n.startswith('Steering')))
    for n_,cortes in(('morro',[((6.16,0,0),(1,0,0))]),('chasis',[((6.16,0,0),(-1,0,0)),((-.4,0,0),(1,0,0)),((0,0,1.1),(0,0,-1))])):
        t=bmesh.new();t.from_mesh(me)
        for co,no in cortes:bmesh.ops.bisect_plane(t,geom=t.verts[:]+t.edges[:]+t.faces[:],plane_co=co,plane_no=no,clear_inner=True)
        x=me.copy();t.to_mesh(x);t.free();o=D.objects.new(n_,x);coll('T').objects.link(o);o.parent=T.root
    for q_ in T.root.children:
        if q_.name.startswith('cab'):q_.scale=(0,0,0)
        if q_.name.startswith('body'):
            t=bmesh.new();t.from_mesh(q_.data);bmesh.ops.delete(t,geom=[f for f in t.faces if f.calc_center_median().z<1.09],context='FACES');t.to_mesh(q_.data);t.free()
    fr=carga(PH+'/truck.glb',RZ,quita=lambda n:not n.startswith('Wheel_1_Left'));du=carga(PH+'/truck.glb',RZ,quita=lambda n:not n.startswith('Wheel_2_Left'))
    for w in(fr,du):   # centrar en su eje de giro
        v=[x.co for x in w.vertices];w.transform(Matrix.Translation((-(min(c.x for c in v)+max(c.x for c in v))/2,-1.095,-.52)))
    iz=[fr,du];de=[]
    for w in iz:c=w.copy();c.transform(Matrix.Scale(-1,4,V((0,1,0))));c.flip_normals();de.append(c)
    for w in T.wh:
        x,y,z=w.location;f=x>5
        if not f and abs(y)<.8:w.scale=(0,0,0);continue
        w.data=(iz if y>0 else de)[0 if f else 1];w.location=(6.5 if f else x,math.copysign(1.095,y),.52)
    blanco=[x for x in me.materials if x and'Paint_Orange'in x.name]
    for x in blanco:
        t_,I=base(x)
        for l in list(I['Base Color'].links):t_.links.remove(l)
        I['Base Color'].default_value=(.72,.73,.71,1)
    for x in set(me.materials)|set(fr.materials)|set(du.materials):
        if x and'Glass'not in x.name:mugre(x,.75)
    # detalle: remaches, soldaduras, luces de galibo, cinta reflectante, matricula, mangueras y faldones
    rv_=m_['dsteel'];b=B()
    for s,xs in((1,1.24),(-1,-1.262)):
        for x in(.1,1.3,2.5,3.7,4.9,6.0):
            for k in range(12):
                for d in(-.045,.045):b.sph(.011,(x+d,s*1.292 if s<0 else 1.272,1.22+k*.195),paint2,(1,.5,1),1)
        for k in range(5):b.box((.09,.03,.045),(.7+k*1.2,s*1.215,3.36),m_['lampo'],.01).box((.32,.006,.05),(.45+k*1.2,s*1.212,1.24),m_['refl'],0).box((.32,.006,.05),(.77+k*1.2,s*1.212,1.24),red,0)
        b.cyl(.02,6,(3,s*1.2,3.5),paint2,(0,pi/2,0),10)
    b.obj('det','T',T.root)
    t=B();z=-3.45
    t.box((.02,.52,.13),(-2.06,-.55,.93+z),wht,.008).box((.5,.02,.5),(-1.7,-1.0,.5+z),rub,.005).box((.5,.02,.5),(-1.7,1.0,.5+z),rub,.005)
    for y in(-1.17,1.17):
        for k in range(9):t.sph(.014,(-1.28-k*.055,y*1.03,3.36-k*.082+z),paint2,(1,1,1),1)
    for k in range(14):t.sph(.016,(-2.245,-1.05+k*.1615,1.45+z),dsteel,(.5,1,1),1)
    for k,c in enumerate((wht,red)*6):t.box((.012,.17,.07),(-2.13,-.93+k*.17,1.22+z),c,0)
    t.obj('det2','T',T.tail)
    base(paint)[1]['Coat Weight'].default_value=.25
def rotulo(txt,h,m,co,padre,loc,rot,al='CENTER'):
    cu=D.curves.new('r','FONT');cu.body=txt;cu.size=h;cu.align_x=al;cu.extrude=.0015;cu.offset=h*.012;x=D.objects.new('x',cu);S.collection.objects.link(x);bpy.context.view_layer.update()
    me=D.meshes.new_from_object(x.evaluated_get(bpy.context.evaluated_depsgraph_get()));D.objects.remove(x);me.materials.clear();me.materials.append(m)
    o=D.objects.new('r',me);coll(co).objects.link(o);o.parent=padre;o.location=loc;o.rotation_euler=rot
def rotulos_():
    w=mat('vinilo',(.78,.78,.74),.4);n=mat('vinilon',(.02,.02,.02),.45)
    for co,y,g_ in(('T_near',-1.236,0),('T',1.212,pi)):
        rotulo('LAKEFIELD',.52,w,co,T.root,(3.05,y,2.62),(pi/2,0,g_));rotulo('WASTE & RECYCLING',.235,w,co,T.root,(3.05,y,2.26),(pi/2,0,g_));rotulo('T-417',.2,w,co,T.root,(5.45 if not g_ else .7,y,3.02),(pi/2,0,g_))
    e=math.atan2(.52,.72)
    rotulo('KEEP CLEAR',.17,w,'T',T.tail,(-1.468,0,-.32),(pi/2-e,0,-pi/2));rotulo('STOPS FREQUENTLY',.1,w,'T',T.tail,(-1.56,0,-.45),(pi/2-e,0,-pi/2))
    rotulo('WARNING',.07,n,'T_near',T.tail,(-1.02,-1.206,-1.62),(pi/2,0,0))
prueba('camion',camion_);prueba('rotulos',rotulos_)
for n_,e_,r_ in(('lampr',.12,.12),('lampo',.35,.15),('lampw',.5,.15)):base(m_[n_])[1]['Emission Strength'].default_value=e_;base(m_[n_])[1]['Roughness'].default_value=r_;base(m_[n_])[1]['Coat Weight'].default_value=1
base(paint)[1]['Base Color'].default_value
for n_,c_n in(('paint',(.018,.125,.145)),('paint2',(.012,.085,.10)),('yel',(.62,.33,.02)),('cut',(.75,.13,.01)),('red',(.42,.02,.015)),('wht',(.62,.62,.59))):
    for l_ in list(base(m_[n_])[1]['Base Color'].links):m_[n_].node_tree.links.remove(l_)
    base(m_[n_])[1]['Base Color'].default_value=(*c_n,1)
def metales():
    tex(m_['rust'],'rusty_metal_02',1.7,False,rel=.8,osc=.75)
    for n,k in(('paint',1.35),('paint2',1.5),('yel',1.35),('wht',.8),('org',.9),('steel',1.5),('dsteel',1.5),('chrome',.4),('rub',.9),('vinilo',1.0),('cut',.5),('blk',.5),('red',.6)):mugre(m_[n],k)
prueba('metales',metales)
# ---------- basura
def basura():
    bl=carga(PH+'/trashbag/trashbag.gltf',ancho=.56);bb=bl.copy()
    pl=mat('plasb',(.62,.64,.65),.3);t,I=base(pl);I['Subsurface Weight'].default_value=.25
    src=bl.materials[0].node_tree;nm=[x.image for x in src.nodes if x.type=='TEX_IMAGE'and x.image and('nor'in x.image.name.lower())]
    if nm:x=t.nodes.new('ShaderNodeTexImage');x.image=nm[0];y=t.nodes.new('ShaderNodeNormalMap');t.links.new(x.outputs[0],y.inputs['Color']);t.links.new(y.outputs[0],I['Normal'])
    bb.materials.clear();bb.materials.append(pl)
    for me in(bl,bb):
        z=[v.co.z for v in me.vertices];me.transform(Matrix.Translation((0,0,-(min(z)+max(z))/2)))
    aviso('bolsa',len(bl.polygons));q_=random.Random(2)
    for i,me in enumerate(ITEM):
        if i<4:pon([me],bb if i==2 else bl);continue
        t=bmesh.new();t.from_mesh(me);long=max(me.vertices,key=lambda v:v.co.length).co.length
        if 4<=i<=9:   # cajas aplastadas
            bmesh.ops.subdivide_edges(t,edges=[e for e in t.edges if e.calc_length()>.1],cuts=5,use_grid_fill=True);s=V((q_.random()*9,)*3)
            from mathutils import noise
            for v in t.verts:v.co+=noise.noise_vector(v.co*4.5+s)*.05+noise.noise_vector(v.co*13+s)*.013
        t.to_mesh(me);t.free()
    for n in('card','card2'):
        t,I=base(m_[n]);w=t.nodes.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=60;w.inputs['Distortion'].default_value=.4;b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.08;t.links.new(t.nodes.new('ShaderNodeTexCoord').outputs['Object'],w.inputs[0]);t.links.new(w.outputs[1],b.inputs['Height']);pega(t,b.outputs[0],I['Normal']);mugre(m_[n],.55,(.10,.06,.03),50)
    for n in('paper','food','ppink','pred','pblue'):mugre(m_[n],.6,(.12,.09,.05),50)
    for n in('pgreen','pblue'):base(m_[n])[1]['Transmission Weight'].default_value=.55;base(m_[n])[1]['Roughness'].default_value=.12
prueba('basura',basura)
def pila():
    t=bmesh.new();uv=t.loops.layers.uv.new('u');n=72;P=[(.255,-.45),(.268,-.44),(.27,-.425),(.27,.40),(.262,.415),(.245,.418)];an=[]
    for r,z in P:an.append([t.verts.new((r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n),z))for i in range(n)])
    for k in range(len(P)-1):
        for i in range(n):
            f=t.faces.new((an[k][i],an[k][(i+1)%n],an[k+1][(i+1)%n],an[k+1][i]));f.smooth=True
            for l,(a,z)in zip(f.loops,((i,P[k][1]),(i+1,P[k][1]),(i+1,P[k+1][1]),(i,P[k+1][1]))):l[uv].uv=(a/n,(z+.45)/.868)
    M=mat('etiq',(1,1,1),.32);u,I=base(M);x=u.nodes.new('ShaderNodeTexImage');x.image=D.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'etiqueta.jpg'));u.links.new(x.outputs[0],I['Base Color']);I['Coat Weight'].default_value=.5;I['Coat Roughness'].default_value=.12
    nz=u.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=9;bp=u.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.10;bp.inputs['Distance'].default_value=.01;u.links.new(nz.outputs[0],bp.inputs['Height']);u.links.new(bp.outputs[0],I['Normal'])
    c_=B();c_.cyl(.25,.02,(0,0,.405),steel,seg=64).cyl(.12,.05,(0,0,.425),steel,seg=48,r2=.105).cyl(.25,.02,(0,0,-.445),steel,seg=64).cyl(.17,.012,(0,0,.417),blk,seg=48)
    k=c_.mesh('tapas');c2=B();c2._add(t,M,Matrix(),True);b_=c2.bm;b_.from_mesh(k);nm=len(c2.m)
    me=D.meshes.new('pila');b_.to_mesh(me);me.materials.append(M)
    # las caras de las tapas llegan con indices propios: se corren un puesto
    tot=len(me.polygons);kk=len(k.polygons)
    for m in k.materials:me.materials.append(m)
    for j,p in enumerate(k.polygons):me.polygons[tot-kk+j].material_index=p.material_index+1
    for o in D.objects:
        if o.type=='MESH'and o.data==mundo.BATT.data and o!=mundo.BATT:o.data=me
    mundo.BATT.data=me
prueba('pila',pila)
def capas():
    for n,c_n,r,m in(('Lp',(.55,.27,.13),.34,1),('Ln',(.028,.028,.032),.62,.15),('ly0',(.55,.27,.13),.34,1),('ly2',(.028,.028,.032),.62,.15),('ly1',(.8,.8,.78),.4,0)):
        M=m_[n];u,I=base(M);I['Base Color'].default_value=(*c_n,1);I['Roughness'].default_value=r;I['Metallic'].default_value=m;z=u.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=14;z.inputs['Detail'].default_value=10;b_=u.nodes.new('ShaderNodeBump');b_.inputs['Strength'].default_value=.22;b_.inputs['Distance'].default_value=.03;u.links.new(z.outputs[0],b_.inputs['Height']);u.links.new(b_.outputs[0],I['Normal'])
        g_=u.nodes.new('ShaderNodeMapRange');g_.inputs[3].default_value=r*.7;g_.inputs[4].default_value=min(1,r*1.5);u.links.new(z.outputs[0],g_.inputs[0]);u.links.new(g_.outputs[0],I['Roughness'])
prueba('capas',capas)
# suelo del taller: cerca hormigon con sombras, lejos la propia foto proyectada
def taller():
    M=m_['floor'];u=M.node_tree;b_=next(x for x in u.nodes if x.type=='BSDF_PRINCIPLED');N=u.nodes.new;L=u.links.new;P=N('ShaderNodeNewGeometry').outputs['Position'];v=N('ShaderNodeVectorMath');v.operation='SUBTRACT';v.inputs[1].default_value=(0,0,1.55);L(P,v.inputs[0]);w=N('ShaderNodeMapping');w.inputs['Rotation'].default_value=(0,0,.6);L(v.outputs[0],w.inputs[0]);x=N('ShaderNodeTexEnvironment');x.image=D.images.load(AR[0]+'/autoshop4k.hdr',check_existing=True);L(w.outputs[0],x.inputs[0]);e=N('ShaderNodeEmission');e.inputs[1].default_value=HD['studio'][1];L(x.outputs[0],e.inputs[0])
    l=N('ShaderNodeVectorMath');l.operation='LENGTH';L(P,l.inputs[0]);r=N('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs[1].default_value=4.5;r.inputs[2].default_value=9.5;L(l.outputs['Value'],r.inputs[0]);e=N('ShaderNodeBsdfTransparent');M.surface_render_method='BLENDED';m=N('ShaderNodeMixShader');L(r.outputs[0],m.inputs[0]);L(b_.outputs[0],m.inputs[1]);L(e.outputs[0],m.inputs[2]);L(m.outputs[0],next(x for x in u.nodes if x.type=='OUTPUT_MATERIAL').inputs[0])
# ---------- personas con esqueleto
GENTE={}
def gente():
    with D.libraries.load(AR[0]+'/personas.blend')as(a,b_):b_.collections=['obrero','cartero','bombero']
    F={c.name.split('.')[0]:c for c in b_.collections}
    def tinta(o,c_n,banda=None,casco=False):
        for i,m in enumerate(o.data.materials):
            M=m.copy();o.material_slots[i].link='OBJECT';o.material_slots[i].material=M;u,I=base(M);h=u.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=0;h.inputs['Value'].default_value=1.05;s_=ent(u,I['Base Color'])
            if not hasattr(s_,'is_output'):continue
            u.links.new(s_,h.inputs['Color']);f=mezcla(u,1,h.outputs[0],c_n,'MULTIPLY')
            if banda:
                g_=u.nodes.new('ShaderNodeSeparateXYZ');u.links.new(u.nodes.new('ShaderNodeTexCoord').outputs['Generated'],g_.inputs[0]);r=u.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';E=r.color_ramp.elements;E[0].color=(0,0,0,1);E[1].position=banda[0];E[1].color=(1,1,1,1)
                for z,k in((banda[0]+.035,0),(banda[1],1),(banda[1]+.035,0),(.10,1),(.13,0)):q_=E.new(z);q_.color=(k,k,k,1)
                u.links.new(g_.outputs[2],r.inputs[0]);f=mezcla(u,r.outputs[0],f,(.75,.76,.74))
            pega(u,f,I['Base Color']);I['Roughness'].default_value=.88
            wn=u.nodes.new('ShaderNodeTexNoise');wn.inputs['Scale'].default_value=7;wn.inputs['Detail'].default_value=5;wn.inputs['Distortion'].default_value=1.2;bm_=u.nodes.new('ShaderNodeBump');bm_.inputs['Strength'].default_value=.55;bm_.inputs['Distance'].default_value=.03;u.links.new(u.nodes.new('ShaderNodeTexCoord').outputs['Object'],wn.inputs['Vector']);u.links.new(wn.outputs[0],bm_.inputs['Height'])
            if I['Normal'].links:u.links.new(I['Normal'].links[0].from_socket,bm_.inputs['Normal'])
            pega(u,bm_.outputs[0],I['Normal']);d_=mezcla(u,wn.outputs[0],(.55,.5,.46),(1.1,1.1,1.1));pega(u,mezcla(u,1,ent(u,I['Base Color']),d_,'MULTIPLY'),I['Base Color'])
    cas=B();cas.sph(.135,(0,0,0),yel,(1,1.18,.82),4).cyl(.19,.014,(0,-.01,-.02),yel,seg=40,r2=.18).box((.02,.30,.02),(0,0,.105),yel,.008,seg=3);cas=cas.mesh('casco')
    for p_ in cas.polygons:p_.use_smooth=True
    gor=B();gor.sph(.1,(0,0,0),navy,(.98,1.18,.80),4).box((.15,.10,.008),(0,-.145,.004),navy,.003,(.18,0,0)).sph(.009,(0,0,.082),navy,(1,1,.6),2);gor=gor.mesh('gorra')
    def viste(P,tipo,co,color,banda,tocado):
        r=P[0]
        for h_ in[x for x in r.children_recursive]:h_.hide_render=True;h_.scale=(0,0,0)
        r.scale=(1,1,1);mp_={};A=next(o for o in F[tipo].objects if o.type=='ARMATURE')
        for o in F[tipo].objects:n=o.copy();mp_[o]=n;coll(co).objects.link(n)
        for o,n in mp_.items():
            if o.parent in mp_:n.parent=mp_[o.parent];n.matrix_parent_inverse=o.matrix_parent_inverse.copy()
            for z in n.modifiers:
                if z.type=='ARMATURE':z.object=mp_[A]
            if 'suit'in o.name:tinta(n,color,banda)
            if tocado=='casco'and'short'in o.name:n.hide_render=True
        a_=mp_[A];a_.parent=r;a_.matrix_parent_inverse=Matrix();a_.location=(0,0,0);a_.rotation_euler=(0,0,pi);a_.rotation_mode='XYZ'
        if tocado:
            h_=D.objects.new('toc',cas if tocado=='casco'else gor);coll(co).objects.link(h_);h_.parent=a_;h_.parent_type='BONE';h_.parent_bone='head';bo=A.data.bones['head'];h_.matrix_parent_inverse=(A.matrix_basis.to_3x3().to_4x4()*0+Matrix.Identity(4))if False else Matrix()
            W=Matrix.Translation(V((0,bo.head_local.y-.012,bo.head_local.z+(.175 if tocado=='casco'else .150))));h_.matrix_basis=(bo.matrix_local@Matrix.Translation((0,bo.length,0))).inverted()@W
        GENTE[r.name]=a_
    hv=(.80,.19,.015)
    viste(WK[0],'obrero','OBRERO',hv,(.70,.84),'gorra');viste(WK2,'obrero','OBRERO2',(.50,.72,.04),(.70,.84),'gorra');viste(MC,'cartero','CARTERO',(.32,.45,.62),None,'gorra')
    for P in FF:viste(P,'bombero','EMER',(.42,.34,.20),(.55,.72),'casco')
    for P in PO:viste(P,'cartero','EMER',(.05,.07,.14),None,'gorra')
def gira(a_,n,R_):
    b_=a_.pose.bones.get(n)
    if b_:L_=b_.bone.matrix_local.to_3x3();b_.rotation_mode='QUATERNION';b_.rotation_quaternion=(L_.inverted()@R_@L_).to_quaternion()
RX=lambda v:Matrix.Rotation(v,3,'X');RY=lambda v:Matrix.Rotation(v,3,'Y')
def pp2(P,x,y,rz=0,walk=None,arms=None,z=0,t=0):
    pp0(P,x,y,rz,walk,arms,z,t);a_=GENTE.get(P[0].name)
    if not a_:return
    s_=math.sin(walk)if walk is not None else 0;k_=math.cos(walk)if walk is not None else 0;A_=arms if arms is not None else(-.45*s_,.45*s_)
    for l,sg,ar,pi_ in(('_l',1,A_[0],s_),('_r',-1,A_[1],-s_)):
        gira(a_,'upperarm'+l,RX(-ar)@RY(sg*(.72 if abs(ar)<1.5 else .5)));gira(a_,'lowerarm'+l,RX(-.28-.5*min(1,abs(ar))));gira(a_,'thigh'+l,RX(-.42*pi_));gira(a_,'calf'+l,RX(.12+.75*max(0,-pi_*.4+k_*sg*.8))if walk is not None else RX(.03));gira(a_,'foot'+l,RX(-.05))
    gira(a_,'spine_02',RX(.05))
pp0=planos.pp
prueba('gente',gente)
if GENTE:
    planos.pp=pp2
# ---------- cesped
def cesped():
    A=set(D.objects);bpy.ops.import_scene.gltf(filepath=PH+'/grass_medium_01/grass_medium_01.gltf');N=[o for o in D.objects if o not in A and o.type=='MESH'][:6];me=[o.data for o in N]
    for o in[o for o in D.objects if o not in A]:D.objects.remove(o)
    c=D.collections.new('mata')
    for x in me:
        o=D.objects.new('mata',x);c.objects.link(o);o.scale=(1.1,1.1,.55)
    b=bmesh.new()
    for y0,y1 in((7.55,9.6),(4.75,5.7),(-12,-7.55),(-5.7,-4.75)):b.faces.new([b.verts.new(v)for v in((-38,y0,-.03),(45,y0,-.03),(45,y1,-.03),(-45,y1,-.03))])
    p=D.meshes.new('verde');b.to_mesh(p);b.free();o=D.objects.new('verde',p);coll('CALLE').objects.link(o);p.materials.append(m_['grass'])
    g=D.node_groups.new('g','GeometryNodeTree');g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=g.nodes.new;L=g.links.new;i=N('NodeGroupInput');u=N('NodeGroupOutput');d=N('GeometryNodeDistributePointsOnFaces');d.inputs['Density'].default_value=26;n=N('GeometryNodeInstanceOnPoints');ci=N('GeometryNodeCollectionInfo');ci.inputs[0].default_value=c;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=False;n.inputs['Pick Instance'].default_value=True
    r=N('FunctionNodeRandomValue');r.data_type='FLOAT_VECTOR';next(x for x in r.inputs if x.name=='Max'and x.enabled).default_value=(0,0,6.28);s=N('FunctionNodeRandomValue');[setattr(next(x for x in s.inputs if x.name==n_ and x.enabled),'default_value',v_)for n_,v_ in(('Min',.5),('Max',1.1))];j=N('GeometryNodeJoinGeometry')
    L(i.outputs[0],d.inputs[0]);L(d.outputs[0],n.inputs[0]);L(ci.outputs[0],n.inputs['Instance']);L(next(x for x in r.outputs if x.enabled),n.inputs['Rotation']);L(next(x for x in s.outputs if x.enabled),n.inputs['Scale']);L(i.outputs[0],j.inputs[0]);L(n.outputs[0],j.inputs[0]);L(j.outputs[0],u.inputs[0])
    o.modifiers.new('g','NODES').node_group=g
prueba('cesped',cesped)
# ---------- cielo: foto real, con el sol de la foto alineado con la lampara
HD={'day':('kloofendal_48d_partly_cloudy_puresky',1.0,5.0,(1,.93,.82)),'dusk':('kloppenheim_06_puresky',.9,2.6,(1,.72,.48)),'studio':('autoshop_01',.55,0,(1,1,1)),'night':('kloppenheim_06_puresky',.05,.25,(.5,.65,1))}
te=nt.nodes.new('ShaderNodeTexEnvironment');mp=nt.nodes.new('ShaderNodeMapping');nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],te.inputs[0])
mi=nt.nodes.new('ShaderNodeVectorMath');mi.operation='MINIMUM';mi.inputs[1].default_value=(12,12,12);nt.links.new(te.outputs[0],mi.inputs[0]);SOL={};lamp0=sun.rotation_euler.copy()
def sol_de(i):
    w,h=i.size;a=np.empty(w*h*4,'f');i.pixels.foreach_get(a);y,x=divmod(int(a.reshape(-1,4)[:,:3].sum(1).argmax()),w);az=-(x+.5)/w*2*pi+pi;return az,(y+.5)/h*pi-pi/2
def env2(k):
    h,f,e,c=HD[k]
    for l in list(bg.inputs[0].links):nt.links.remove(l)
    nt.links.new(mi.outputs[0],bg.inputs[0]);i=te.image=D.images.load(PH+'/'+h+'.hdr',check_existing=True);bg.inputs[1].default_value=f;sun.data.energy=e;sun.data.color=c;sun.data.angle=.012
    if k=='studio':mp.inputs['Rotation'].default_value=(0,0,.6);return
    if k not in SOL:SOL[k]=sol_de(i);print('SOL',k,[round(math.degrees(v))for v in SOL[k]],flush=True)
    az,el=SOL[k];el=max(el,.16);d=lamp0.to_matrix()@V((0,0,1));q_=math.atan2(d.y,d.x);sun.rotation_euler=V((math.cos(q_)*math.cos(el),math.sin(q_)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler();mp.inputs['Rotation'].default_value=(0,0,az-q_)
escena.env=env2;HD['studio']=('../autoshop4k',.55,0,(1,1,1));prueba('taller',taller)
# ---------- fuego y humo simulados
VO=[]
def rejas(n):
    F=sorted(glob.glob(VD+'/'+n+'/*.vdb'));v=D.volumes.new(n);v.filepath=F[len(F)//2];v.grids.load();print('VDB',n,len(F),[g_.name for g_ in v.grids],v.grids.error_message,flush=True);D.volumes.remove(v);return F
def humo_mat(n,dens,emi,col,ad='density'):
    M=D.materials.new(n);M.use_nodes=True;t=M.node_tree
    for x in list(t.nodes):
        if x.type!='OUTPUT_MATERIAL':t.nodes.remove(x)
    p=t.nodes.new('ShaderNodeVolumePrincipled');p.inputs['Color'].default_value=(*col,1);p.inputs['Density'].default_value=dens;p.inputs['Density Attribute'].default_value=ad;p.inputs['Anisotropy'].default_value=.2;I=p.inputs
    if emi:
        a=t.nodes.new('ShaderNodeAttribute');a.attribute_name=emi[0];r=t.nodes.new('ShaderNodeValToRGB');E=r.color_ramp.elements;E[0].position=.02;E[0].color=(0,0,0,1);E[1].position=1;E[1].color=(1,.75,.32,1)
        for q_,c in((.2,(.35,.03,.002,1)),(.5,(1,.22,.02,1))):e=E.new(q_);e.color=c
        m=t.nodes.new('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=emi[2];t.links.new(a.outputs['Fac'],m.inputs[0]);t.links.new(m.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],I['Emission Color']);m2=t.nodes.new('ShaderNodeMath');m2.operation='MULTIPLY';m2.inputs[1].default_value=emi[1];t.links.new(m.outputs[0],m2.inputs[0]);t.links.new(m2.outputs[0],I['Emission Strength'])
    t.links.new(p.outputs[0],next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL').inputs['Volume']);return M
def caja(p):
    import openvdb as vdb
    lo=V((1e9,)*3);hi=-lo
    for g_ in vdb.readAllGridMetadata(p):
        if g_.name not in('density','temperature','flames','flame','fuel'):continue
        r=vdb.read(p,g_.name);a,b_=r.evalActiveVoxelBoundingBox()
        for c in((a[0],a[1],a[2]),(b_[0],b_[1],b_[2])):
            w=r.transform.indexToWorld(c);lo=V(map(min,lo,w));hi=V(map(max,hi,w))
    return lo,hi
SIM={}
def sim(n,k,dens,emi,col,alto):   # k copias
    F=sorted(glob.glob(VD+'/'+n+'/*.vdb'),key=lambda s:int(''.join(ch for ch in os.path.basename(s).split('_')[-1]if ch.isdigit())));v=D.volumes.new(n);v.filepath=F[len(F)//2];v.grids.load();G=[g_.name for g_ in v.grids];print('VDB',n,len(F),G,v.grids.error_message,flush=True)
    lo,hi=caja(F[int(len(F)*.6)]);print('CAJA',n,[round(x,2)for x in(*lo,*hi)],flush=True);up=2 if hi.z-lo.z>=.8*(hi.y-lo.y)else 1
    e=next((x for x in('flames','flame','temperature')if x in G),None);M=humo_mat('v_'+n,dens,(e,*emi)if e else None,col,'density'if'density'in G else e);o=[]
    for i in range(k):
        w=v if i==0 else v.copy();w.materials.append(M);x=D.objects.new(n,w);coll('FX').objects.link(x);x.location=(0,0,-90);o.append(x)
    SIM[n]=(F,lo,hi,up,o)
def sitio(n,i,fr,pos,alto,giro=0,ancho=1,bucle=True):
    F,lo,hi,up,o=SIM[n];x=o[i];a=int(len(F)*.35);x.data.filepath=F[a+int(fr)%(len(F)-a)if bucle else min(len(F)-1,int(fr))]
    h=(hi-lo)[up];k=alto/h;c=(lo+hi)/2;R_=Matrix.Rotation(giro,4,'Z')@(Matrix.Rotation(pi/2,4,'X')if up==1 else Matrix());b=V((c.x,c.y,lo.z)if up==2 else(c.x,lo.y,c.z))
    x.matrix_world=Matrix.Translation(V(pos))@Matrix.Diagonal((k*ancho,k*ancho,k,1))@R_@Matrix.Translation(-b)
def fuego_():
    sim('hoguera',8,1.2,(7,1.7),(.05,.045,.04),1);sim('explosion',1,7,(34,1.15),(.07,.06,.055),1);sim('incendio',4,5.5,(16,1.0),(.045,.04,.038),1)
prueba('fuego',fuego_)
def quita_v():
    for n in SIM:
        for x in SIM[n][4]:x.location=(0,0,-900)
def fire2(areas,t,k=1,smoke=1,seed=0,h=1.7,wind=(-.5,.25)):
    f=int(t*24);j=0
    for i,A in enumerate(areas[:8]):
        w=A[5]*k
        if w<.04:continue
        g=min(1.4,w)**.6;c=((A[0]+A[1])/2,(A[2]+A[3])/2,A[4]-.3);an=max(A[1]-A[0],A[3]-A[2])
        if smoke>.25 and'incendio'in SIM and j<4:sitio('incendio',j,f+j*47,c,8.5*g*(.75+.4*min(1,smoke)),(0,2.4,4.4,5.6)[j]*.25+pi*.85,1);j+=1
        elif'hoguera'in SIM:al=1.7*h/1.7*g;sitio('hoguera',i,f+i*31,c,al,i*1.9,clamp(an/al*1.1,.8,1.7))
    if flash.data.energy==0 and areas:
        A=max(areas,key=lambda q_:q_[5]);flash.location=((A[0]+A[1])/2,(A[2]+A[3])/2,A[4]+.35);flash.data.energy=420*min(1.3,A[5]*k)*(1+.22*math.sin(t*23)+.12*math.sin(t*41))
nof0=mundo.nofire
def nof2():nof0();quita_v()
boom0=mundo.boom
def boom2(t,c=(2.4,0,3.4)):
    boom0(t,c)
    for x in mundo.EX:x[0].location=(0,0,-90)
    mundo.ring.location=(0,0,-90)
    if t>=0 and'explosion'in SIM:sitio('explosion',0,t*26+2,(c[0],c[1],.4),15,0,1,False)
for w in(planos,escena,mundo):
    for a_,b_ in(('fire',fire2),('nofire',nof2),('boom',boom2)):
        if hasattr(w,a_):setattr(w,a_,b_)
flash.visible_camera=False;flash.data.specular_factor=.15;flash.data.shadow_soft_size=.35;flash.data.color=(1,.42,.12)
for P in(*KD,)if GENTE else(*WK,MC,*KD,*FF,*PO):P[0].scale=(0,0,0)   # sin munecos
for l in(key,fill,rim):l.data.energy*=.55
def dentro():   # la basura no atraviesa la chapa
    h_=mundo.HB2
    if not COL['SOLA'].hide_render and h_.location.z>.5:cam.location.z+=.452-h_.location.z;h_.location.z=.452;h_.rotation_euler=(0,0,h_.rotation_euler.z+3.6)
    for o,*_ in T.load+T.hop:
        if o.location.z>-50:
            o.location.y=clamp(o.location.y,-.84,.84)
            if o.location.x<.3 and COL['T_near'].hide_render is False:o.location.z=clamp(o.location.z,.98,3.0);o.location.x=max(o.location.x,-1.72)
            if o.location.x>0:o.location.z=clamp(o.location.z,1.42,3.14)
# ---------- render
MOTOR=os.environ.get('MOTOR','BLENDER_EEVEE');SPP=int(os.environ.get('SPP','48'));S.render.engine=MOTOR;S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(os.environ.get('EXPO','0'))
ee.use_raytracing=True;ee.ray_tracing_options.resolution_scale='2';ee.taa_render_samples=SPP;ee.volumetric_tile_size='4';ee.volumetric_samples=96;ee.use_volumetric_shadows=True;ee.volumetric_start=.5;ee.volumetric_end=70
def ciclos():
    c=S.cycles;P=bpy.context.preferences.addons['cycles'].preferences;P.compute_device_type='METAL';P.get_devices()
    for d in P.devices:d.use=d.type=='METAL'
    c.device='GPU';c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.04;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.volume_step_rate=2
if MOTOR=='CYCLES':prueba('ciclos',ciclos)
print('OBJ',len(D.objects),'caras',sum(len(m.polygons)for m in D.meshes),round(time.time()-t0,1),flush=True)
S.render.image_settings.file_format='PNG'
for f in map(int,AR[2].split(',')):
    S.frame_set(f);upd(f);dentro();t=time.time();S.render.filepath=OUT+'/%05d.png'%f
    bpy.ops.render.render(write_still=True);print('R',MOTOR,SPP,f,round(time.time()-t,1),flush=True)
