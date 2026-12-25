# Capa realista v7. La escena se evalúa por fotograma, incluso en pruebas no consecutivas.
# Uso: blender -b -P real.py -- <activos> <salida> <fotogramas>
import sys,os,time,json,math,glob,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import escena,planos,mundo;from escena import *
import numpy as np
AR=sys.argv[sys.argv.index('--')+1:];PH=AR[0]+'/ph';VD=AR[0]+'/vdb';OUT=os.path.abspath(AR[1]);os.makedirs(OUT,exist_ok=True)
def aviso(*a):print('AVISO',*a,flush=True)

# ---------- utilidades
def carga(p,M=Matrix(),alto=None,ancho=None,quita=None):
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

def mezcla(t,f,a,b,modo='MIX'):
    x=t.nodes.new('ShaderNodeMixRGB');x.blend_type=modo
    for s,v in zip(x.inputs,(f,a,b)):
        if hasattr(v,'is_output'):t.links.new(v,s)
        elif s.type=='RGBA':s.default_value=(*v,1)if hasattr(v,'__len__')and len(v)==3 else v if hasattr(v,'__len__')else(v,v,v,1)
        else:s.default_value=v
    return x.outputs[0]

def ent(t,s):
    return s.links[0].from_socket if s.links else tuple(s.default_value)if s.type=='RGBA'else s.default_value

def pega(t,o,s):
    for l in list(s.links):t.links.remove(l)
    t.links.new(o,s)

def tex(M,n,tam,mundo_=True,tinte=None,rel=1,osc=1):
    t,I=base(M);N=t.nodes.new;q=N('ShaderNodeNewGeometry').outputs['Position']if mundo_ else N('ShaderNodeTexCoord').outputs['Object']
    mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/tam,)*3;t.links.new(q,mp.inputs[0])
    def T_(s,c):
        x=N('ShaderNodeTexImage');x.image=img(n+s,c);x.projection='BOX';x.projection_blend=.25;t.links.new(mp.outputs[0],x.inputs[0]);return x.outputs[0]
    d=T_('_d.jpg',1);gr=N('ShaderNodeTexNoise');gr.inputs['Scale'].default_value=.32;gr.inputs['Detail'].default_value=6;t.links.new(q,gr.inputs['Vector'])
    r=N('ShaderNodeMapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=.66*osc;r.inputs[4].default_value=1.06*osc;t.links.new(gr.outputs[0],r.inputs[0])
    d=mezcla(t,1,d,r.outputs[0],'MULTIPLY')
    if tinte:d=mezcla(t,1,d,tinte,'MULTIPLY')
    pega(t,d,I['Base Color']);pega(t,T_('_r.jpg',0),I['Roughness']);nm=N('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=rel;t.links.new(T_('_n.jpg',0),nm.inputs['Color']);pega(t,nm.outputs[0],I['Normal'])

def mugre(M,k=1,c=(.085,.062,.042),alto=2.6,rug=.85,fijo=False):
    if M.get('mugre'):return
    M['mugre']=1;t,I=base(M);N=t.nodes.new;L=t.links.new;tc_=N('ShaderNodeTexCoord');tc_.object=T.root;p=N('ShaderNodeNewGeometry').outputs['Position']if fijo else tc_.outputs['Object']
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
    ao=N('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.25;rin=mat_('SUBTRACT',1,ao.outputs['AO'])
    f=mat_('ADD',mat_('MULTIPLY',mat_('MAXIMUM',ch,0),.42),mat_('MULTIPLY',mat_('MAXIMUM',ma,0),.35));f=mat_('ADD',f,mat_('MULTIPLY',baja,.48));f=mat_('ADD',f,mat_('MULTIPLY',rin,.6))
    x=N('ShaderNodeMath');x.operation='MULTIPLY';x.use_clamp=True;L(f,x.inputs[0]);x.inputs[1].default_value=k;f=mat_('MINIMUM',x.outputs[0],.88)
    pega(t,mezcla(t,f,ent(t,I['Base Color']),c),I['Base Color']);r=ent(t,I['Roughness']);pega(t,mezcla(t,f,r,rug),I['Roughness'])
    if not I['Normal'].links:
        b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.14;b.inputs['Distance'].default_value=.02;L(ruido((3,3,3),4),b.inputs['Height']);L(b.outputs[0],I['Normal'])

m_=D.materials
def prueba(n,f):
    try:f()
    except Exception:import traceback;aviso(n,traceback.format_exc()[-420:])

# ---------- suelos, asfalto con desgaste de carriles y vertedero sin tiling ni verde
def suelos():
    tex(m_['asph'],'asphalt_02',3.2,osc=.54);tex(m_['conc'],'concrete_pavement',2.6,osc=.84)
    # Suciedad y huellas de rodadura en el asfalto (carriles y cunetas mas oscuros)
    t,I=base(m_['asph']);N=t.nodes.new;L=t.links.new;P=N('ShaderNodeNewGeometry').outputs['Position']
    sy=N('ShaderNodeSeparateXYZ');L(P,sy.inputs[0]);ab=N('ShaderNodeMath');ab.operation='ABSOLUTE';L(sy.outputs[1],ab.inputs[0])
    # Cuneta cerca de y=+-4.2 y rodadura cerca de y=+-2.1
    rn=N('ShaderNodeTexNoise');rn.inputs['Scale'].default_value=.45;rn.inputs['Detail'].default_value=7;L(P,rn.inputs['Vector'])
    d0=mezcla(t,.25,ent(t,I['Base Color']),(.022,.023,.025),'MULTIPLY')
    pega(t,mezcla(t,rn.outputs[0],ent(t,I['Base Color']),d0),I['Base Color'])
    tex(m_['grass'],'leafy_grass',2.2,tinte=(.68,.84,.46))
    tex(m_['floor'],'concrete_floor_worn_001',3.5,osc=.72)
    base(m_['floor'])[1]['Emission Strength'].default_value=0;mugre(m_['line'],.9,(.06,.06,.06),50)
    # Tierra del vertedero: mezcla dual-escala sin repeticion y tono tierra/grava compactada (cero musgo verde)
    if os.path.exists(PH+'/brown_mud_leaves_01_d.jpg'):
        t,I=base(m_['dirt']);N=t.nodes.new;L=t.links.new;P=N('ShaderNodeNewGeometry').outputs['Position']
        def lk(sc,rot):
            mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/sc,)*3;mp.inputs['Rotation'].default_value=(0,0,rot);L(P,mp.inputs[0])
            im1=N('ShaderNodeTexImage');im1.image=img('brown_mud_leaves_01_d.jpg',1);im1.projection='BOX';im1.projection_blend=.3;L(mp.outputs[0],im1.inputs[0])
            im2=N('ShaderNodeTexImage');im2.image=img('brown_mud_leaves_01_n.jpg',0);im2.projection='BOX';im2.projection_blend=.3;L(mp.outputs[0],im2.inputs[0])
            im3=N('ShaderNodeTexImage');im3.image=img('brown_mud_leaves_01_r.jpg',0);im3.projection='BOX';im3.projection_blend=.3;L(mp.outputs[0],im3.inputs[0])
            return im1.outputs[0],im2.outputs[0],im3.outputs[0]
        d1,n1,r1=lk(2.4,0);d2,n2,r2=lk(9.5,1.1)
        msk=N('ShaderNodeTexNoise');msk.inputs['Scale'].default_value=.18;msk.inputs['Detail'].default_value=5;L(P,msk.inputs['Vector'])
        d=mezcla(t,msk.outputs[0],d1,d2)
        hs=N('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.52;hs.inputs['Value'].default_value=.62;L(d,hs.inputs['Color'])
        d=mezcla(t,1,hs.outputs[0],(.62,.52,.42),'MULTIPLY')
        pega(t,d,I['Base Color'])
        r_=mezcla(t,msk.outputs[0],r1,r2);pega(t,r_,I['Roughness'])
        nm=N('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=1.55;L(mezcla(t,msk.outputs[0],n1,n2),nm.inputs['Color']);pega(t,nm.outputs[0],I['Normal'])
    else:
        mugre(m_['dirt'],1.2,(.09,.06,.04),40,rug=.95,fijo=True)
    cf=D.objects.get('camaf')
    if cf:cf.hide_render=True;cf.location.z=-90
    t_obj=D.objects.get('tierra')
    if t_obj and t_obj.type=='MESH':
        bm=bmesh.new();bm.from_mesh(t_obj.data)
        from mathutils import noise
        for v in bm.verts:
            p=v.co
            rut=-.22*(math.exp(-((p.y-1.35)/.38)**2)+math.exp(-((p.y+1.35)/.38)**2)) if abs(p.y)<4.0 else 0
            # Ola de tierra empujada delante de la pala del buldocer
            wave=.42*math.exp(-((p.x-2.6)/2.2)**2 - (p.y/2.8)**2)
            n1=noise.noise(V((p.x*.20,p.y*.20,1.3)))*.45+noise.noise(V((p.x*.85,p.y*.85,3.7)))*.14
            v.co.z+=rut+wave+n1*(.45 if abs(p.y)<3.2 else 1.0)
        bm.to_mesh(t_obj.data);bm.free()
        for p_ in t_obj.data.polygons:p_.use_smooth=True
        bpy.context.view_layer.update()
        mw=t_obj.matrix_world;mwi=mw.inverted()
        for cn in('VERT','CAMA'):
            if cn not in COL:continue
            for o in COL[cn].objects:
                if o==t_obj or o.name in('camaf','tierra')or o.type!='MESH':continue
                p0=mwi@V((o.location.x,o.location.y,25.0))
                hit,loc,_,_=t_obj.ray_cast(p0,V((0,0,-1)))
                if hit:o.location.z=(mw@loc).z+.02
prueba('suelos',suelos)

def casas():
    modelos=[('family-house',13.2),('bungalow',12.6),('victorian-house',10.5)]
    if os.path.exists(PH+'/townhouses.glb'):modelos.append(('townhouses',13.5))
    H=[carga(PH+'/%s.glb'%n,ancho=w)for n,w in modelos]
    for me in H:
        y=min(v.co.y for v in me.vertices);me.transform(Matrix.Translation((0,-5.4-y,0)))
        for x in me.materials:
            if x and not any(z in x.name for z in('Glass','Brass')):mugre(x,.50,(.14,.12,.10),3.5,fijo=True)
    for k,o in enumerate(mundo.HM):pon([o],H[k%len(H)])
    for o in list(D.objects):
        if o.type=='MESH' and o.data==mundo.GAR:o.location.z=-90
    valla=mat('valla',(.24,.18,.13),.88);mugre(valla,.7,(.08,.07,.05),2.0,fijo=True)
    for s in(-1,1):
        for k in range(-8,9):
            x0=k*15+1.2;fv=B()
            fv.box((7.5,.10,1.65),(0,0,.82),valla,.01)
            for px in(-3.6,-1.2,1.2,3.6):fv.box((.14,.14,1.8),(px,0,.9),valla,.01)
            fv.obj('val_%d_%d'%(s,k),'CALLE'if s>0 else'CERCA',None,(x0,s*11.2,0))
    for k in range(-4,10):
        o=inst(H[(k+1)%len(H)],'CALLE',None,(k*17+8,-36,0));o.rotation_euler=(0,0,pi)
    for y_ in(-24,-12,0,12,24):
        o=inst(H[abs(y_)%len(H)],'CALLE',None,(128,y_,0));o.rotation_euler=(0,0,-pi/2)
prueba('casas',casas)

def arboles():
    H=[carga(PH+'/%s.glb'%n,alto=a)for n,a in(('oak-tree',7.8),('autumn-maple',6.8),('birch-tree',8.4))]
    distant=H.copy()
    for idx,name,height in ((1,'island_tree_02',7.8),):
        path=os.path.join(PH,name,name+'.gltf')
        if not os.path.isfile(path):
            aviso('tree missing',name)
            continue
        try:
            tree_mesh=carga(path,alto=height)
            print('R tree',name,len(tree_mesh.polygons),flush=True)
            H[idx]=tree_mesh
        except Exception as exc:aviso('tree',name,str(exc))
    for a,b_ in zip(mundo.TR,H):
        for obj in D.objects:
            if obj.type=='MESH' and obj.data==a:
                obj.data=b_ if abs(obj.location.x)<23 else distant[0]
        for x in b_.materials:
            if x and x.node_tree and any(node.type=='BSDF_PRINCIPLED' for node in x.node_tree.nodes) and ('Lea'in x.name or'leaf'in x.name.lower()):
                t,I=base(x);h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.90 if b_==H[1]else .74;h.inputs['Value'].default_value=.58 if b_==H[1]else .76;o_=ent(t,I['Base Color'])
                if hasattr(o_,'is_output'):t.links.new(o_,h.inputs['Color']);pega(t,h.outputs[0],I['Base Color'])
                I['Roughness'].default_value=.62
                if'Subsurface Weight'in I:I['Subsurface Weight'].default_value=.18
    H=distant
    q_=random.Random(21)
    for k in range(-9,11):
        o=inst(H[k%3],'CALLE',None,(k*11+3,-26-q_.uniform(0,4),0));sc=q_.uniform(1.0,1.45);o.scale=(sc,sc,sc);o.rotation_euler=(0,0,q_.uniform(0,6))
    for y_ in(-32,-20,-9,0,9,20,32):
        o=inst(H[abs(y_)%3],'CALLE',None,(116+q_.uniform(-4,4),y_,0));sc=q_.uniform(1.15,1.55);o.scale=(sc,sc,sc);o.rotation_euler=(0,0,q_.uniform(0,6))
    if os.path.exists(PH+'/fire_hydrant/fire_hydrant.gltf'):
        fh=carga(PH+'/fire_hydrant/fire_hydrant.gltf',alto=.82)
        for x_ in(-28,14,52):inst(fh,'CALLE',None,(x_,5.05,.08))
        for x_ in(-14,28,66):inst(fh,'CERCA',None,(x_,-5.05,.08))
    if os.path.exists(PH+'/stop-sign.glb'):
        ss=carga(PH+'/stop-sign.glb',alto=2.55)
        o=inst(ss,'CALLE',None,(76,5.2,.08));o.rotation_euler=(0,0,-pi/2)
    for o in COL['CALLE'].objects:
        if o.type=='MESH'and o.data==mundo.LP and abs(o.location.x-2)<1.5:o.location.x=-6.5
prueba('arboles',arboles)

def coches():
    H=[carga(PH+'/%s.glb'%n,RZ)for n in('executive-sedan','luxury-suv','hot-hatchback','sport-sedan')]
    for i,a in enumerate(mundo.CM):pon([a],H[[0,1,2,1,3][i]])
prueba('coches',coches)

def emergencias():
    X='../extra/';f_=carga(PH+'/'+X+'fire-engine.glb',RZ);mundo.FE.data=f_;planos.pc.data=carga(PH+'/'+X+'police-suv.glb',RZ)
    for y in f_.materials:
        if not y:continue
        nm=y.name.lower();t_,I=base(y)
        if any(k in nm for k in('led','lamp','lens','beacon','flash','light'))and'black'not in nm and'wall'not in nm and'case'not in nm:
            col=(1,.04,.02,1)if'red'in nm or'led'in nm else(1,.55,.04,1)if'amber'in nm else(1,.95,.85,1)
            I['Emission Color'].default_value=col;I['Emission Strength'].default_value=18.0
        elif'glass'in nm:
            I['Roughness'].default_value=.05;I['Base Color'].default_value=(.015,.022,.03,1)
        else:
            I['Roughness'].default_value=max(I['Roughness'].default_value,.28)
            mugre(y,.68,(.09,.07,.05),2.4,fijo=True)
    for n_,dx,col in(('fe_red',2.7,(1,.05,.01)),('fe_blu',2.7,(.03,.20,1))):
        l=D.lights.new(n_,'POINT');l.energy=2600;l.color=col;l.shadow_soft_size=.22
        o=D.objects.new(n_,l);coll('EMER').objects.link(o);o.parent=mundo.FE;o.location=(dx,.65 if'red'in n_ else-.65,3.55)
    k=carga(PH+'/'+X+'bulldozer.glb',RZ,alto=4.4)
    for y in k.materials:
        if not y:continue
        nm=y.name.lower();t_,I=base(y)
        if'glass'in nm:
            I['Base Color'].default_value=(.015,.020,.024,1);I['Roughness'].default_value=.04;I['Metallic'].default_value=.35
            if'Alpha'in I:I['Alpha'].default_value=.82
        elif'yellow'in nm:
            I['Base Color'].default_value=(.54,.30,.016,1);I['Roughness'].default_value=.42;I['Metallic'].default_value=.28
            mugre(y,1.5,(.10,.07,.04),2.4,rug=.94,fijo=False)
        elif'track'in nm or'steel'in nm or'black'in nm:
            I['Metallic'].default_value=.68;I['Roughness'].default_value=.55
            mugre(y,1.55,(.11,.08,.045),1.8,rug=.95,fijo=False)
        else:
            mugre(y,1.0,(.10,.07,.04),2.2,fijo=False)
    for o in list(COL['COMPAC'].objects):
        if o.type=='MESH':o.scale=(0,0,0)
    o=D.objects.new('bull',k);COL['COMPAC'].objects.link(o);o.parent=mundo.CMP
prueba('emergencias',emergencias)

# ---------- camion protagonista + neumaticos con dibujo y polvo
CNG_CAGE=None
def camion_():
    global CNG_CAGE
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
    for w in(fr,du):
        v=[x.co for x in w.vertices];w.transform(Matrix.Translation((-(min(c.x for c in v)+max(c.x for c in v))/2,-1.095,-.52)))
    iz=[fr,du];de=[]
    for w in iz:c=w.copy();c.transform(Matrix.Scale(-1,4,V((0,1,0))));c.flip_normals();de.append(c)
    for w in T.wh:
        x,y,z=w.location;f=x>5
        if not f and abs(y)<.8:w.scale=(0,0,0);continue
        w.data=(iz if y>0 else de)[0 if f else 1];w.location=(6.5 if f else x,math.copysign(1.095,y),.52)
    for x in me.materials:
        if x and'Paint_Orange'in x.name:
            t_,I=base(x)
            for l in list(I['Base Color'].links):t_.links.remove(l)
            I['Base Color'].default_value=(.72,.73,.71,1)
    for w in(fr,du):
        for x in w.materials:
            if not x:continue
            nm=x.name.lower();t_,I=base(x)
            if any(k in nm for k in('rim','white','wheel','steel','paint')):
                for l in list(I['Base Color'].links):t_.links.remove(l)
                I['Base Color'].default_value=(.44,.45,.46,1);I['Metallic'].default_value=.72;I['Roughness'].default_value=.38
            elif any(k in nm for k in('rub','tire','black')):
                # Relieve de goma y polvo de carretera en neumaticos
                I['Base Color'].default_value=(.032,.031,.030,1);I['Roughness'].default_value=.84
                wv=t_.nodes.new('ShaderNodeTexWave');wv.wave_type='RINGS';wv.rings_direction='Y';wv.inputs['Scale'].default_value=18;wv.inputs['Distortion'].default_value=1.5
                bp=t_.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.015
                t_.links.new(t_.nodes.new('ShaderNodeTexCoord').outputs['Object'],wv.inputs['Vector']);t_.links.new(wv.outputs[0],bp.inputs['Height']);pega(t_,bp.outputs[0],I['Normal'])
    for x in set(me.materials)|set(fr.materials)|set(du.materials):
        if x and'Glass'not in x.name:mugre(x,.82)
    b=B()
    for s in(1,-1):
        for x in(.1,1.3,2.5,3.7,4.9,6.0):
            for k in range(12):
                for d in(-.045,.045):b.sph(.011,(x+d,s*1.292 if s<0 else 1.272,1.22+k*.195),paint2,(1,.5,1),1)
        for k in range(5):b.box((.09,.03,.045),(.7+k*1.2,s*1.215,3.36),m_['lampo'],.01).box((.32,.006,.05),(.45+k*1.2,s*1.212,1.24),m_['refl'],0).box((.32,.006,.05),(.77+k*1.2,s*1.212,1.24),red,0)
        b.cyl(.02,6,(3,s*1.2,3.5),paint2,(0,pi/2,0),10)
        for dz in(-.04,.04):b.cyl(.016,5.8,(3.0,s*1.19,3.42+dz),rub,(0,pi/2,0),8)
    b.obj('det','T',T.root)
    pl=B();pl.box((3.95,.024,1.12),(3.05,-1.296,2.48),paint,.01)
    for rx in(1.18,4.92):
        for rz in(2.02,2.94):pl.sph(.015,(rx,-1.312,rz),dsteel,(1,.5,1),1)
    pl.obj('sign_near','T_near',T.root)
    pl2=B();pl2.box((3.95,.024,1.12),(3.05,1.276,2.48),paint,.01);pl2.obj('sign_far','T',T.root)
    t=B();z=-3.45
    t.box((.03,.56,.16),(-2.06,-.55,.93+z),dsteel,.008).box((.02,.50,.12),(-2.075,-.55,.93+z),wht,.004)
    for dy in(-.21,.21):t.sph(.009,(-2.09,-.55+dy,.97+z),dsteel,(1,1,1),1)
    t.box((.5,.02,.5),(-1.7,-1.0,.5+z),rub,.005).box((.5,.02,.5),(-1.7,1.0,.5+z),rub,.005)
    for y in(-1.0,1.0):
        t.box((.05,.24,.28),(-2.19,y,1.20+z),dsteel,.012).box((.03,.17,.21),(-2.228,y,1.20+z),m_['lampr'],.01)
        t.box((.05,.24,.15),(-1.71,y,2.95+z),dsteel,.012).box((.03,.18,.09),(-1.752,y,2.95+z),m_['lampo'],.01)
    for y in(-1.17,1.17):
        for k in range(9):t.sph(.014,(-1.28-k*.055,y*1.03,3.36-k*.082+z),paint2,(1,1,1),1)
    for k in range(14):t.sph(.016,(-2.245,-1.05+k*.1615,1.45+z),dsteel,(.5,1,1),1)
    for k,c in enumerate((wht,red)*6):t.box((.012,.17,.07),(-2.13,-.93+k*.17,1.22+z),c,0)
    t.obj('det2','T',T.tail)
    for o in list(COL['T_cov'].objects):
        if o.name.startswith('cover'):o.scale=(0,0,0)
    cv=B();sh=mat('shroud',(.74,.75,.73),.38,.12);mugre(sh,.85,(.10,.08,.06),2.0)
    cv.prism([(.65,3.50),(.92,4.10),(3.78,4.10),(4.08,3.50)],-1.15,1.15,sh)
    cv.box((2.92,2.34,.04),(2.35,0,4.11),dsteel,.01).box((3.48,2.34,.05),(2.35,0,3.52),dsteel,.01)
    for s in(-1,1):
        for k in range(7):cv.box((.28,.035,.042),(1.35+k*.34,s*1.16,3.82),dsteel,.005).box((.28,.035,.042),(1.35+k*.34,s*1.16,3.70),dsteel,.005)
        for rx in(.95,1.65,2.35,3.05,3.75):cv.box((.04,.025,.58),(rx,s*1.155,3.80),dsteel,.005)
        cv.box((.32,.025,.32),(1.15,s*1.165,3.80),mat('cng_b',(.02,.18,.52),.35),.005,(0,pi/4,0))
    cv.obj('cover_hi','T_cov',T.root)
    cg=B()
    for y in(-1.10,1.10):
        cg.cyl(.026,3.10,(2.34,y,4.06),dsteel,(0,pi/2,0),12)
        for x in(.82,1.58,2.34,3.10,3.86):cg.cyl(.024,.54,(x,y,3.79),dsteel,(0,0,0),10)
        cg.cyl(.014,2.6,(2.34,y*.97,3.82),chrome,(0,pi/2,0),10)
    for x in(.82,3.86):cg.cyl(.026,2.20,(x,0,4.06),dsteel,(pi/2,0,0),12)
    for i in range(5):
        tx=1.3+i*.52
        for y in(-.75,.75):cg.cyl(.215,.05,(tx,y,3.78),dsteel,(pi/2,0,0),28)
        for y in(-1.02,1.02):cg.cyl(.011,.18,(tx,y,3.82),chrome,(0,0,0),8)
    CNG_CAGE=cg.obj('cng_cage','T',T.root)
    bx=B();z=-3.45;gv=mat('btn_g',(.04,.32,.10),.35,.05)
    bx.box((.34,.11,.48),(-1.75,-1.24,1.85+z),dsteel,.018)
    enamel=mat('nema',(.64,.36,.016),.36,.27,bump=.04,bs=260)
    mugre(enamel,.52,(.13,.061,.012),1.85)
    bx.box((.30,.04,.44),(-1.75,-1.28,1.85+z),enamel,.009,seg=6)
    for px in (-1.875,-1.625):
        for pz in (1.66,2.04):
            bx.cyl(.010,.004,(px,-1.301,pz+z),dsteel,(pi/2,0,0),32)
            bx.cyl(.007,.006,(px,-1.305,pz+z),steel,(pi/2,0,0),6)
            for angle in (.35,.35+pi/2):
                bx.box((.009,.001,.0017),(px,-1.308,pz+z),blk,0,(0,angle,0))
    bx.cyl(.014,.65,(-1.75,-1.24,2.40+z),dsteel,(0,0,0),10)
    for i,(cm_,rad)in enumerate(((red,.024),(gv,.022),(blk,.022))):
        px=-1.83+i*.08
        bx.cyl(.035,.008,(px,-1.302,1.93+z),rub,(pi/2,0,0),48)
        bx.cyl(.032,.025,(px,-1.30,1.93+z),chrome,(pi/2,0,0),48)
        bx.cyl(.026,.004,(px,-1.312,1.93+z),rub,(pi/2,0,0),48)
        if i==1:
            B().cyl(rad,.035,(0,0,0),cm_,(pi/2,0,0),32).obj('packer_green','T_near',T.tail)
        else:bx.cyl(rad,.035,(px,-1.315,1.93+z),cm_,(pi/2,0,0),32)
    bx.box((.22,.015,.070),(-1.75,-1.30,1.72+z),wht,.003)
    bx.obj('nema_box','T_near',T.tail)
    base(paint)[1]['Coat Weight'].default_value=.20

def rotulo(txt,h,m,co,padre,loc,rot,al='CENTER'):
    cu=D.curves.new('r','FONT');cu.body=txt;cu.size=h;cu.align_x=al;cu.extrude=.005;cu.offset=h*.010
    x=D.objects.new('x',cu);S.collection.objects.link(x);bpy.context.view_layer.update()
    me=D.meshes.new_from_object(x.evaluated_get(bpy.context.evaluated_depsgraph_get()));D.objects.remove(x)
    me.transform(Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4())
    me.materials.clear();me.materials.append(m)
    o=D.objects.new('r',me);coll(co).objects.link(o);o.parent=padre;o.location=(0,0,0)

def rotulos_():
    w=mat('vinilo',(.82,.82,.78),.38);n=mat('vinilon',(.02,.02,.02),.45);bl=mat('pl_az',(.05,.15,.45),.4)
    for co,y,g_ in(('T_near',-1.312,0),('T',1.292,pi)):
        rotulo('LAKEFIELD',.46,w,co,T.root,(3.05,y,2.56),(pi/2,0,g_))
        rotulo('WASTE & RECYCLING',.21,w,co,T.root,(3.05,y,2.20),(pi/2,0,g_))
        rotulo('T-417',.16,w,co,T.root,(5.45 if not g_ else .70,y+.06 if not g_ else y-.06,3.05),(pi/2,0,g_))
    e=math.atan2(.52,.72)
    rotulo('KEEP CLEAR',.16,w,'T',T.tail,(-1.468,0,-.32),(pi/2-e,0,-pi/2))
    rotulo('STOPS FREQUENTLY',.095,w,'T',T.tail,(-1.56,0,-.45),(pi/2-e,0,-pi/2))
    rotulo('417-LFD',.085,bl,'T',T.tail,(-2.092,-.55,.90-3.45),(pi/2,0,-pi/2))
    rotulo('PACKER',.036,n,'T_near',T.tail,(-1.75,-1.312,1.71-3.45),(pi/2,0,0))
    for i,word in enumerate(('STOP','START','RESET')):
        rotulo(word,.014,n,'T_near',T.tail,(-1.83+i*.08,-1.302,1.863-3.45),(pi/2,0,0))
    rotulo('CNG',.14,w,'T_cov',T.root,(1.15,-1.182,3.74),(pi/2,0,0))
    rotulo('CNG',.14,w,'T_cov',T.root,(1.15,1.182,3.74),(pi/2,0,pi))
prueba('camion',camion_);prueba('rotulos',rotulos_)

for n_,e_,r_ in(('lampr',1.8,.10),('lampo',1.6,.12),('lampw',2.5,.15)):
    base(m_[n_])[1]['Emission Strength'].default_value=e_;base(m_[n_])[1]['Roughness'].default_value=r_;base(m_[n_])[1]['Coat Weight'].default_value=1
for n_,c_n in(('paint',(.016,.115,.134)),('paint2',(.010,.076,.090)),('yel',(.58,.31,.02)),('cut',(.36,.075,.012)),('red',(.40,.02,.015)),('wht',(.66,.66,.63))):
    for l_ in list(base(m_[n_])[1]['Base Color'].links):m_[n_].node_tree.links.remove(l_)
    base(m_[n_])[1]['Base Color'].default_value=(*c_n,1)
base(m_['cut'])[1]['Metallic'].default_value=.25;base(m_['cut'])[1]['Roughness'].default_value=.42

def metales():
    tex(m_['rust'],'rusty_metal_02',1.6,False,rel=.95,osc=.72)
    if os.path.exists(PH+'/metal_plate_d.jpg'):
        tex(m_['steel'],'metal_plate',1.5,False,tinte=(.68,.70,.72),rel=.65,osc=.85);base(m_['steel'])[1]['Metallic'].default_value=.78
        tex(m_['dsteel'],'metal_plate',1.5,False,tinte=(.24,.26,.28),rel=.7,osc=.7);base(m_['dsteel'])[1]['Metallic'].default_value=.72
    for n,k in(('paint',1.55),('paint2',1.65),('yel',1.4),('wht',.9),('org',.95),('steel',1.25),('dsteel',1.25),('chrome',.35),('rub',.95),('vinilo',.85),('cut',.4),('blk',.55),('red',.65)):mugre(m_[n],k)
    t_,I=base(m_['carb']);I['Base Color'].default_value=(.022,.024,.028,1);I['Roughness'].default_value=.28;I['Coat Weight'].default_value=.6;I['Coat Roughness'].default_value=.18
    ch=t_.nodes.new('ShaderNodeTexChecker');ch.inputs['Scale'].default_value=140;bp=t_.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.18;bp.inputs['Distance'].default_value=.005
    t_.links.new(t_.nodes.new('ShaderNodeTexCoord').outputs['Object'],ch.inputs['Vector']);t_.links.new(ch.outputs['Fac'],bp.inputs['Height']);pega(t_,bp.outputs[0],I['Normal'])
prueba('metales',metales)

# ---------- basura realista (polietileno flexible con rugosidad variable, no plastico duro)
def basura():
    bl=carga(PH+'/trashbag/trashbag.gltf',ancho=.56);bb=bl.copy()
    # Suavizar brillo duro de bolsas negras: rugosidad variable 0.24..0.56
    for bm_ in bl.materials:
        if not bm_:continue
        t_,I=base(bm_);nz=t_.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=12;nz.inputs['Detail'].default_value=6
        mr=t_.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=.26;mr.inputs[4].default_value=.58
        t_.links.new(t_.nodes.new('ShaderNodeTexCoord').outputs['Object'],nz.inputs['Vector']);t_.links.new(nz.outputs[0],mr.inputs[0]);pega(t_,mr.outputs[0],I['Roughness'])
    pl=mat('plasb',(.54,.56,.55),.42);t,I=base(pl);I['Subsurface Weight'].default_value=.22
    src=bl.materials[0].node_tree;nm=[x.image for x in src.nodes if x.type=='TEX_IMAGE'and x.image and('nor'in x.image.name.lower())]
    if nm:x=t.nodes.new('ShaderNodeTexImage');x.image=nm[0];y=t.nodes.new('ShaderNodeNormalMap');t.links.new(x.outputs[0],y.inputs['Color']);t.links.new(y.outputs[0],I['Normal'])
    bb.materials.clear();bb.materials.append(pl)
    for me in(bl,bb):
        z=[v.co.z for v in me.vertices];me.transform(Matrix.Translation((0,0,-(min(z)+max(z))/2)))
    aviso('bolsa',len(bl.polygons));q_=random.Random(2)
    from mathutils import noise
    for i,me in enumerate(ITEM):
        if i<4:pon([me],bb if i==2 else bl);continue
        t=bmesh.new();t.from_mesh(me)
        if 4<=i<=9:
            bmesh.ops.subdivide_edges(t,edges=[e for e in t.edges if e.calc_length()>.1],cuts=4,use_grid_fill=True);s=V((q_.random()*9,)*3)
            for v in t.verts:v.co+=noise.noise_vector(v.co*4.5+s)*.052+noise.noise_vector(v.co*13+s)*.015
        else:
            s=V((q_.random()*9,)*3)
            for v in t.verts:v.co+=noise.noise_vector(v.co*7+s)*.024
        t.to_mesh(me);t.free()
    for n,col in(('card',(.28,.18,.10)),('card2',(.34,.23,.13)),('paper',(.45,.42,.36)),('food',(.18,.12,.06)),('ppink',(.26,.22,.20)),('pred',(.30,.08,.06)),('pblue',(.08,.16,.28)),('pgreen',(.06,.18,.09))):
        for l_ in list(base(m_[n])[1]['Base Color'].links):m_[n].node_tree.links.remove(l_)
        base(m_[n])[1]['Base Color'].default_value=(*col,1);base(m_[n])[1]['Roughness'].default_value=.88 if n in('card','card2','paper','food')else .40
    for n in('card','card2'):
        t,I=base(m_[n]);w=t.nodes.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=60;w.inputs['Distortion'].default_value=.4;b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.14;t.links.new(t.nodes.new('ShaderNodeTexCoord').outputs['Object'],w.inputs[0]);t.links.new(w.outputs[1],b.inputs['Height']);pega(t,b.outputs[0],I['Normal']);mugre(m_[n],.78,(.08,.05,.03),50)
    for n in('paper','food','ppink','pred','pblue'):mugre(m_[n],.82,(.10,.08,.05),50)
    for n in('pgreen','pblue'):base(m_[n])[1]['Transmission Weight'].default_value=.45;base(m_[n])[1]['Roughness'].default_value=.20
prueba('basura',basura)

# ---------- pila macro (etiqueta limpia) y laminas microscopicas finas con ondulacion fisica
def pila():
    t=bmesh.new();uv=t.loops.layers.uv.new('u');n=96
    P=[(.245,-.45),(.266,-.442),(.270,-.422),(.270,.385),(.258,.402),(.262,.410),(.242,.414)]
    an=[]
    for r,z in P:an.append([t.verts.new((r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n),z))for i in range(n)])
    for k in range(len(P)-1):
        for i in range(n):
            f=t.faces.new((an[k][i],an[k][(i+1)%n],an[k+1][(i+1)%n],an[k+1][i]));f.smooth=True
            for l,(a,z)in zip(f.loops,((i,P[k][1]),(i+1,P[k][1]),(i+1,P[k+1][1]),(i,P[k+1][1]))):l[uv].uv=(a/n,(z+.45)/.864)
    M=mat('etiq',(1,1,1),.32);u,I=base(M);x=u.nodes.new('ShaderNodeTexImage');x.image=D.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'etiqueta.jpg'))
    u.links.new(x.outputs[0],I['Base Color']);I['Coat Weight'].default_value=.38;I['Coat Roughness'].default_value=.22
    nz=u.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=36;nz.inputs['Detail'].default_value=10;bp=u.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.04;bp.inputs['Distance'].default_value=.004
    u.links.new(nz.outputs[0],bp.inputs['Height']);u.links.new(bp.outputs[0],I['Normal'])
    al=mat('alu_cap',(.76,.78,.80),.22,1.0);au,aI=base(al)
    an_=au.nodes.new('ShaderNodeTexWave');an_.wave_type='RINGS';an_.rings_direction='Z';an_.inputs['Scale'].default_value=45;ab=au.nodes.new('ShaderNodeBump');ab.inputs['Strength'].default_value=.06;ab.inputs['Distance'].default_value=.004
    au.links.new(au.nodes.new('ShaderNodeTexCoord').outputs['Object'],an_.inputs['Vector']);au.links.new(an_.outputs[0],ab.inputs['Height']);au.links.new(ab.outputs[0],aI['Normal'])
    c_=B();c_.cyl(.248,.018,(0,0,.406),al,seg=64).cyl(.215,.010,(0,0,.417),blk,seg=64).cyl(.115,.046,(0,0,.432),al,seg=64,r2=.102).cyl(.085,.010,(0,0,.456),al,seg=48,r2=.078).cyl(.248,.018,(0,0,-.446),al,seg=64)
    k=c_.mesh('tapas');c2=B();c2._add(t,M,Matrix(),True);b_=c2.bm;b_.from_mesh(k)
    me=D.meshes.new('pila');b_.to_mesh(me);me.materials.append(M)
    tot=len(me.polygons);kk=len(k.polygons)
    for m in k.materials:me.materials.append(m)
    for j,p in enumerate(k.polygons):me.polygons[tot-kk+j].material_index=p.material_index+1
    for o in D.objects:
        if o.type=='MESH'and o.data==mundo.BATT.data and o!=mundo.BATT:o.data=me
    mundo.BATT.data=me
prueba('pila',pila)

def capas():
    # Laminas realisticamente finas (no tableros gruesos) con microestructura Voronoi y estrias de cobre
    for k,(o,_,_)in enumerate(mundo.LAY):
        s_=o.modifiers.get('s')
        if s_:s_.thickness=.065 if k==0 else(.020 if k==1 else .075)
    for n,c_n,r,m,sc,bs,vor in(('Lp',(.66,.31,.14),.24,1.0,110,.36,False),('Ln',(.030,.032,.036),.74,.14,280,.85,True),('Lf',(.88,.90,.89),.82,0.0,340,.75,True),('ly0',(.66,.31,.14),.24,1.0,110,.36,False),('ly2',(.030,.032,.036),.74,.14,280,.85,True),('ly1',(.88,.90,.89),.82,0.0,340,.75,True)):
        if n not in m_:continue
        M=m_[n];u,I=base(M);I['Base Color'].default_value=(*c_n,1);I['Roughness'].default_value=r;I['Metallic'].default_value=m
        if'Alpha'in I:I['Alpha'].default_value=1.0 if n!='Lf'else .94
        tc=u.nodes.new('ShaderNodeTexCoord').outputs['Object']
        if vor:
            z=u.nodes.new('ShaderNodeTexVoronoi');z.inputs['Scale'].default_value=sc;u.links.new(tc,z.inputs['Vector']);out_=z.outputs['Distance']
        else:
            mp_=u.nodes.new('ShaderNodeMapping');mp_.inputs['Scale'].default_value=(1.0,9.0,1.0);u.links.new(tc,mp_.inputs['Vector'])
            z=u.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=sc;z.inputs['Detail'].default_value=12;u.links.new(mp_.outputs[0],z.inputs['Vector']);out_=z.outputs[0]
        b_=u.nodes.new('ShaderNodeBump');b_.inputs['Strength'].default_value=bs;b_.inputs['Distance'].default_value=.018;u.links.new(out_,b_.inputs['Height']);pega(u,b_.outputs[0],I['Normal'])
        g_=u.nodes.new('ShaderNodeMapRange');g_.inputs[3].default_value=max(.08,r*.65);g_.inputs[4].default_value=min(.98,r*1.35);u.links.new(out_,g_.inputs[0]);pega(u,g_.outputs[0],I['Roughness'])
prueba('capas',capas)

MACRO_BG=mat('macro_fl',(.020,.022,.026),.45,.08);mugre(MACRO_BG,.4,(.010,.011,.013),10,rug=.72,fijo=True)
def taller():
    M=m_['floor'];u=M.node_tree;b_=next(x for x in u.nodes if x.type=='BSDF_PRINCIPLED');N=u.nodes.new;L=u.links.new;P=N('ShaderNodeNewGeometry').outputs['Position']
    l=N('ShaderNodeVectorMath');l.operation='LENGTH';L(P,l.inputs[0]);r=N('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs[1].default_value=5.5;r.inputs[2].default_value=12.0;L(l.outputs['Value'],r.inputs[0])
    e=N('ShaderNodeBsdfTransparent');M.surface_render_method='BLENDED';m=N('ShaderNodeMixShader');L(r.outputs[0],m.inputs[0]);L(b_.outputs[0],m.inputs[1]);L(e.outputs[0],m.inputs[2]);L(m.outputs[0],next(x for x in u.nodes if x.type=='OUTPUT_MATERIAL').inputs[0])

# ---------- personas: piel con SSS + poros, ropa con sheen textil y poses naturales
GENTE={}
def gente():
    with D.libraries.load(AR[0]+'/personas.blend')as(a,b_):b_.collections=['obrero','cartero','bombero']
    F={c.name.split('.')[0]:c for c in b_.collections}
    def piel(o):
        for i,m in enumerate(o.data.materials):
            if not m:continue
            M=m.copy();o.material_slots[i].link='OBJECT';o.material_slots[i].material=M;u,I=base(M)
            I['Roughness'].default_value=.48
            if'Subsurface Weight'in I:I['Subsurface Weight'].default_value=.22
            if'Subsurface Scale'in I:I['Subsurface Scale'].default_value=.012
            if'Specular IOR Level'in I:I['Specular IOR Level'].default_value=.35
            nz=u.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=320;nz.inputs['Detail'].default_value=8
            bp=u.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.06;bp.inputs['Distance'].default_value=.003
            u.links.new(u.nodes.new('ShaderNodeTexCoord').outputs['Object'],nz.inputs['Vector']);u.links.new(nz.outputs[0],bp.inputs['Height'])
            if I['Normal'].links:u.links.new(I['Normal'].links[0].from_socket,bp.inputs['Normal'])
            pega(u,bp.outputs[0],I['Normal'])
    def tinta(o,c_n,banda=None):
        for i,m in enumerate(o.data.materials):
            M=m.copy();o.material_slots[i].link='OBJECT';o.material_slots[i].material=M;u,I=base(M)
            h=u.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=0;h.inputs['Value'].default_value=1.0
            s_=ent(u,I['Base Color'])
            if not hasattr(s_,'is_output'):continue
            u.links.new(s_,h.inputs['Color']);f=mezcla(u,1,h.outputs[0],c_n,'MULTIPLY')
            if banda:
                g_=u.nodes.new('ShaderNodeSeparateXYZ');u.links.new(u.nodes.new('ShaderNodeTexCoord').outputs['Generated'],g_.inputs[0])
                r=u.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';E=r.color_ramp.elements;E[0].color=(0,0,0,1);E[1].position=banda[0];E[1].color=(1,1,1,1)
                for z,k in((banda[0]+.035,0),(banda[1],1),(banda[1]+.035,0),(.10,1),(.13,0)):q_=E.new(z);q_.color=(k,k,k,1)
                u.links.new(g_.outputs[2],r.inputs[0]);f=mezcla(u,r.outputs[0],f,(.70,.72,.70))
            pega(u,f,I['Base Color']);I['Roughness'].default_value=.92
            if'Specular IOR Level'in I:I['Specular IOR Level'].default_value=.08
            if'Sheen Weight'in I:I['Sheen Weight'].default_value=.45
            wn=u.nodes.new('ShaderNodeTexNoise');wn.inputs['Scale'].default_value=18;wn.inputs['Detail'].default_value=7;wn.inputs['Distortion'].default_value=.9
            bm_=u.nodes.new('ShaderNodeBump');bm_.inputs['Strength'].default_value=.48;bm_.inputs['Distance'].default_value=.016
            u.links.new(u.nodes.new('ShaderNodeTexCoord').outputs['Object'],wn.inputs['Vector']);u.links.new(wn.outputs[0],bm_.inputs['Height'])
            if I['Normal'].links:u.links.new(I['Normal'].links[0].from_socket,bm_.inputs['Normal'])
            pega(u,bm_.outputs[0],I['Normal']);d_=mezcla(u,wn.outputs[0],(.58,.54,.50),(1.06,1.06,1.06));pega(u,mezcla(u,1,ent(u,I['Base Color']),d_,'MULTIPLY'),I['Base Color'])
    cm_y=mat('casco_m',(.56,.40,.04),.42,.08);mugre(cm_y,.7,(.06,.05,.04),2.0)
    cm_n=mat('gorra_m',(.03,.05,.12),.94,0);mugre(cm_n,.5,(.04,.04,.04),2.0)
    cas=B();cas.sph(.116,(0,.008,.012),cm_y,(1.02,1.16,.76),4).cyl(.155,.014,(0,.028,-.026),cm_y,seg=36,r2=.148).box((.022,.23,.024),(0,.01,.095),cm_y,.008,seg=3).box((.068,.014,.082),(0,-.112,.038),red,.006);cas=cas.mesh('casco')
    for p_ in cas.polygons:p_.use_smooth=True
    gor=B()
    gor.sph(.098,(0,.002,.006),cm_n,(1,1.15,.85),4)
    gor.sph(.098,(0,.002,-.009),cm_n,(1.01,1.16,.19),4)
    gor.sph(.007,(0,.002,.089),cm_n,(1,1,.6),2)
    visor=bmesh.new()
    strips=[]
    for i in range(25):
        x=i/12-1
        y=-.099+.041*x*x
        z=-.009-.021*x*x
        strips.append([visor.verts.new((.088*x,y-d*(.083-.018*x*x),z-.012*d-h))
                       for d,h in ((0,0),(1,0),(1,.005),(0,.005))])
    for a,b in zip(strips,strips[1:]):
        for j in range(4):visor.faces.new((a[j-1],a[j],b[j],b[j-1]))
    visor.faces.new(strips[0][::-1]);visor.faces.new(strips[-1])
    bmesh.ops.recalc_face_normals(visor,faces=list(visor.faces))
    gor._add(visor,cm_n,Matrix(),True)
    gor=gor.mesh('gorra')
    for p_ in gor.polygons:p_.use_smooth=True
    bol=B().box((.09,.30,.24),(.22,-.04,1.02),mat('satchel',(.06,.09,.15),.88),.025).box((.03,.04,.55),(.16,.02,1.28),blk,.008,(.25,0,0)).mesh('satchel')
    def viste(P,tipo,co,color,banda,tocado,bolsa=False):
        r=P[0]
        for h_ in[x for x in r.children_recursive]:h_.hide_render=True;h_.scale=(0,0,0)
        r.scale=(1,1,1);mp_={};A=next(o for o in F[tipo].objects if o.type=='ARMATURE')
        for o in F[tipo].objects:n=o.copy();mp_[o]=n;coll(co).objects.link(n)
        for o,n in mp_.items():
            if o.parent in mp_:n.parent=mp_[o.parent];n.matrix_parent_inverse=o.matrix_parent_inverse.copy()
            for z in n.modifiers:
                if z.type=='ARMATURE':z.object=mp_[A]
            if 'suit'in o.name or 'shirt'in o.name or 'pant'in o.name:tinta(n,color,banda)
            elif 'human'in o.name.lower() or 'body'in o.name.lower() or 'base'in o.name.lower():piel(n)
            if tocado=='casco'and'short'in o.name:n.hide_render=True
        a_=mp_[A];a_.parent=r;a_.matrix_parent_inverse=Matrix();a_.location=(0,0,0);a_.rotation_euler=(0,0,pi);a_.rotation_mode='XYZ'
        if tocado:
            h_=D.objects.new('toc',cas if tocado=='casco'else gor);coll(co).objects.link(h_);h_.parent=a_;h_.parent_type='BONE';h_.parent_bone='head'
            bo=A.data.bones['head'];h_.matrix_parent_inverse=Matrix()
            W=Matrix.Translation(V((0,bo.head_local.y-.006,bo.head_local.z+(.102 if tocado=='casco'else .086))))
            h_.matrix_basis=(bo.matrix_local@Matrix.Translation((0,bo.length,0))).inverted()@W
        if bolsa:
            bo_=D.objects.new('satchel',bol);coll(co).objects.link(bo_);bo_.parent=a_
        GENTE[r.name]=a_
    viste(WK[0],'obrero','OBRERO',(.66,.16,.016),(.70,.84),'gorra')
    viste(WK2,'obrero','OBRERO2',(.42,.62,.04),(.70,.84),'gorra')
    viste(MC,'cartero','CARTERO',(.24,.34,.46),None,'gorra',bolsa=True)
    for P in FF:viste(P,'bombero','EMER',(.34,.28,.16),(.55,.72),'casco')
    for P in PO:viste(P,'cartero','EMER',(.04,.06,.12),None,'gorra')

def gira(a_,n,R_):
    b_=a_.pose.bones.get(n)
    if b_:L_=b_.bone.matrix_local.to_3x3();b_.rotation_mode='QUATERNION';b_.rotation_quaternion=(L_.inverted()@R_@L_).to_quaternion()

RX=lambda v:Matrix.Rotation(v,3,'X');RY=lambda v:Matrix.Rotation(v,3,'Y');RZ3=lambda v:Matrix.Rotation(v,3,'Z')
def pp2(P,x,y,rz=0,walk=None,arms=None,z=0,t=0):
    pp0(P,x,y,rz,walk,arms,z,t);a_=GENTE.get(P[0].name)
    if not a_:return
    s_=math.sin(walk)if walk is not None else 0;k_=math.cos(walk)if walk is not None else 0;A_=arms if arms is not None else(-.28*s_,.28*s_)
    for l,sg,ar,pi_ in(('_l',1,A_[0],s_),('_r',-1,A_[1],-s_)):
        ar_=clamp(ar,-.5,1.1)
        gira(a_,'upperarm'+l,RX(-ar_*.55)@RY(sg*.46))
        gira(a_,'lowerarm'+l,RX(-.18-.30*min(1,abs(ar_))))
        gira(a_,'thigh'+l,RX(-.32*pi_))
        gira(a_,'calf'+l,RX(.08+.55*max(0,-pi_*.4+k_*sg*.60))if walk is not None else RX(.04))
        gira(a_,'foot'+l,RX(-.03))
    gira(a_,'spine_02',RX(.03));gira(a_,'head',RZ3(0))

def crew2(u,mode=0):
    poses=[(-11.2,-2.3,-1.25,(.15,.25),.10,.15),(-13.0,-0.4,-1.70,(.30,.65),.16,-.18),(-10.6,1.6,-2.05,(.05,.15),.06,.22),(-14.0,2.2,-1.45,(.55,.35),.12,-.10)]
    for i,P in enumerate(FF):
        px,py,rz,ar,sp,hd=poses[i]
        pp2(P,px,py,rz,None,ar);a_=GENTE.get(P[0].name)
        if a_:gira(a_,'spine_02',RX(sp));gira(a_,'head',RZ3(hd))
    for i,P in enumerate(PO):
        px,py,rz,ar=[(-15.0,-3.1,-1.15,(.10,.12)),(-16.2,-1.6,-1.65,(.18,.28))][i]
        pp2(P,px,py,rz,None,ar)

pp0=planos.pp
prueba('gente',gente)
if GENTE:
    planos.pp=pp2;planos.crew=crew2

# ---------- cesped 3D
def cesped():
    A=set(D.objects);bpy.ops.import_scene.gltf(filepath=PH+'/grass_medium_01/grass_medium_01.gltf');N=[o for o in D.objects if o not in A and o.type=='MESH'][:6];me=[o.data for o in N]
    for o in[o for o in D.objects if o not in A]:D.objects.remove(o)
    c=D.collections.new('mata')
    for x in me:o=D.objects.new('mata',x);c.objects.link(o);o.scale=(1.1,1.1,.55)
    b=bmesh.new()
    for y0,y1 in((7.55,9.6),(4.75,5.7),(-12,-7.55),(-5.7,-4.75)):b.faces.new([b.verts.new(v)for v in((-38,y0,-.03),(55,y0,-.03),(55,y1,-.03),(-45,y1,-.03))])
    p=D.meshes.new('verde');b.to_mesh(p);b.free();o=D.objects.new('verde',p);coll('CALLE').objects.link(o);p.materials.append(m_['grass'])
    g=D.node_groups.new('g','GeometryNodeTree');g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=g.nodes.new;L=g.links.new;i=N('NodeGroupInput');u=N('NodeGroupOutput');d=N('GeometryNodeDistributePointsOnFaces');d.inputs['Density'].default_value=26;n=N('GeometryNodeInstanceOnPoints');ci=N('GeometryNodeCollectionInfo');ci.inputs[0].default_value=c;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=False;n.inputs['Pick Instance'].default_value=True
    r=N('FunctionNodeRandomValue');r.data_type='FLOAT_VECTOR';next(x for x in r.inputs if x.name=='Max'and x.enabled).default_value=(0,0,6.28);s=N('FunctionNodeRandomValue');[setattr(next(x for x in s.inputs if x.name==n_ and x.enabled),'default_value',v_)for n_,v_ in(('Min',.5),('Max',1.1))];j=N('GeometryNodeJoinGeometry')
    L(i.outputs[0],d.inputs[0]);L(d.outputs[0],n.inputs[0]);L(ci.outputs[0],n.inputs['Instance']);L(next(x for x in r.outputs if x.enabled),n.inputs['Rotation']);L(next(x for x in s.outputs if x.enabled),n.inputs['Scale']);L(i.outputs[0],j.inputs[0]);L(n.outputs[0],j.inputs[0]);L(j.outputs[0],u.inputs[0])
    o.modifiers.new('g','NODES').node_group=g
prueba('cesped',cesped)

# ---------- cielo HDRI + fondo oscuro puro para macros
HD={'day':('kloofendal_48d_partly_cloudy_puresky',.95,4.8,(1,.92,.80)),'dusk':('kloppenheim_06_puresky',.72,2.1,(1,.68,.42)),'studio':('../autoshop4k',.50,0,(1,1,1)),'night':('kloppenheim_06_puresky',.05,.25,(.5,.65,1))}
te=nt.nodes.new('ShaderNodeTexEnvironment');mp=nt.nodes.new('ShaderNodeMapping');nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],te.inputs[0])
mi=nt.nodes.new('ShaderNodeVectorMath');mi.operation='MINIMUM';mi.inputs[1].default_value=(14,14,14);nt.links.new(te.outputs[0],mi.inputs[0]);SOL={};lamp0=sun.rotation_euler.copy()
lp_w=nt.nodes.new('ShaderNodeLightPath');bg_dark=nt.nodes.new('ShaderNodeBackground');bg_dark.inputs[0].default_value=(.006,.008,.012,1);bg_dark.inputs[1].default_value=1.0
mx_w=nt.nodes.new('ShaderNodeMixShader');mul_w=nt.nodes.new('ShaderNodeMath');mul_w.operation='MULTIPLY';mul_w.inputs[1].default_value=0.0
nt.links.new(lp_w.outputs['Is Camera Ray'],mul_w.inputs[0]);nt.links.new(mul_w.outputs[0],mx_w.inputs[0]);nt.links.new(bg.outputs[0],mx_w.inputs[1]);nt.links.new(bg_dark.outputs[0],mx_w.inputs[2])
nt.links.new(mx_w.outputs[0],next(x for x in nt.nodes if x.type=='OUTPUT_WORLD').inputs['Surface'])

def sol_de(i):
    w,h=i.size;a=np.empty(w*h*4,'f');i.pixels.foreach_get(a);y,x=divmod(int(a.reshape(-1,4)[:,:3].sum(1).argmax()),w);az=-(x+.5)/w*2*pi+pi;return az,(y+.5)/h*pi-pi/2
def env2(k):
    h,f,e,c=HD[k]
    for l in list(bg.inputs[0].links):nt.links.remove(l)
    nt.links.new(mi.outputs[0],bg.inputs[0]);i=te.image=D.images.load(PH+'/'+h+'.hdr',check_existing=True);bg.inputs[1].default_value=f;sun.data.energy=e;sun.data.color=c;sun.data.angle=.014
    if k=='studio':mp.inputs['Rotation'].default_value=(0,0,.6);return
    if k not in SOL:SOL[k]=sol_de(i);print('SOL',k,[round(math.degrees(v))for v in SOL[k]],flush=True)
    az,el=SOL[k];el=max(el,.16);d=lamp0.to_matrix()@V((0,0,1));q_=math.atan2(d.y,d.x);sun.rotation_euler=V((math.cos(q_)*math.cos(el),math.sin(q_)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler();mp.inputs['Rotation'].default_value=(0,0,az-q_)
escena.env=env2;prueba('taller',taller)

# ---------- fuego, humo turbulento y explosion con detalle interno + chispas incandescentes
def humo_mat(n,dens,emi,col,ad='density',pw=1.5,aniso=.52):
    M=D.materials.new(n);M.use_nodes=True;t=M.node_tree
    for x in list(t.nodes):
        if x.type!='OUTPUT_MATERIAL':t.nodes.remove(x)
    p=t.nodes.new('ShaderNodeVolumePrincipled');p.inputs['Color'].default_value=(*col,1);p.inputs['Density'].default_value=dens;p.inputs['Density Attribute'].default_value=ad;p.inputs['Anisotropy'].default_value=aniso;I=p.inputs
    if emi and emi[1]>0:
        a=t.nodes.new('ShaderNodeAttribute');a.attribute_name=emi[0]
        m=t.nodes.new('ShaderNodeMath');m.operation='MULTIPLY';m.use_clamp=True;m.inputs[1].default_value=emi[2];t.links.new(a.outputs['Fac'],m.inputs[0])
        po=t.nodes.new('ShaderNodeMath');po.operation='POWER';po.use_clamp=True;po.inputs[1].default_value=pw;t.links.new(m.outputs[0],po.inputs[0])
        r=t.nodes.new('ShaderNodeValToRGB');E=r.color_ramp.elements
        E[0].position=.08;E[0].color=(0,0,0,1);E[1].position=.94;E[1].color=(1,.96,.82,1)
        for q_,c in((.22,(.52,.03,.002,1)),(.48,(1,.24,.008,1)),(.76,(1,.70,.12,1))):e=E.new(q_);e.color=c
        t.links.new(po.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],I['Emission Color'])
        m2=t.nodes.new('ShaderNodeMath');m2.operation='MULTIPLY';m2.inputs[1].default_value=emi[1];t.links.new(po.outputs[0],m2.inputs[0]);t.links.new(m2.outputs[0],I['Emission Strength'])
    t.links.new(p.outputs[0],next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL').inputs['Volume']);return M

def caja(p):
    import openvdb as vdb
    lo=V((1e9,)*3);hi=-lo
    for g_ in vdb.readAllGridMetadata(p):
        if g_.name not in('density','temperature','flames','flame','fuel'):continue
        r=vdb.read(p,g_.name);a,b_=r.evalActiveVoxelBoundingBox()
        for c in((a[0],a[1],a[2]),(b_[0],b_[1],b_[2])):w=r.transform.indexToWorld(c);lo=V(map(min,lo,w));hi=V(map(max,hi,w))
    return lo,hi

SIM={}
def sim(n,k,dens,emi,col,pw=1.5,aniso=.52):
    F=sorted(glob.glob(VD+'/'+n+'/*.vdb'),key=lambda s:int(''.join(ch for ch in os.path.basename(s).split('_')[-1]if ch.isdigit())))
    if not F:aviso('sin_vdb',n);return
    v=D.volumes.new(n);v.filepath=F[len(F)//2];v.grids.load();G=[g_.name for g_ in v.grids];print('VDB',n,len(F),G,v.grids.error_message,flush=True)
    lo,hi=caja(F[int(len(F)*.6)]);print('CAJA',n,[round(x,2)for x in(*lo,*hi)],flush=True);up=2 if hi.z-lo.z>=.8*(hi.y-lo.y)else 1
    e=next((x for x in('flames','flame','temperature')if x in G),None);M=humo_mat('v_'+n,dens,(e,*emi)if e else None,col,'density'if'density'in G else e,pw,aniso);o=[]
    for i in range(k):w=v if i==0 else v.copy();w.materials.append(M);x=D.objects.new(n,w);coll('FX').objects.link(x);x.location=(0,0,-90);o.append(x)
    SIM[n]=(F,lo,hi,up,o)

def sitio(n,i,fr,pos,alto,giro=0,ancho=1,bucle=True):
    F,lo,hi,up,o=SIM[n];x=o[i];a=int(len(F)*.35);x.data.filepath=F[a+int(fr)%(len(F)-a)if bucle else min(len(F)-1,int(fr))]
    h=(hi-lo)[up];k=alto/h;c=(lo+hi)/2;R_=Matrix.Rotation(giro,4,'Z')@(Matrix.Rotation(pi/2,4,'X')if up==1 else Matrix());b=V((c.x,c.y,lo.z)if up==2 else(c.x,lo.y,c.z))
    x.matrix_world=Matrix.Translation(V(pos))@Matrix.Diagonal((k*ancho,k*ancho,k,1))@R_@Matrix.Translation(-b)

def fuego_():
    # Densidad calibrada para mostrar llamas naranjas vivas y humo turbulento con detalle interno
    sim('hoguera',8,2.2,(12.0,1.18),(.05,.042,.034),1.65,.38)
    sim('explosion',1,4.7,(32.0,1.16),(.057,.045,.036),1.38,.36)
    sim('incendio',6,7.8,(16.0,.80),(.052,.047,.044),1.65,.35)
    if 'incendio' in SIM:
        for x in SIM['incendio'][4][4:]:
            x.data.materials.clear()
            x.data.materials.append(humo_mat('soot',6.2,None,(.058,.053,.051),aniso=.27))
prueba('fuego',fuego_)

# 120 chispas incandescentes para la explosion (08380)
sp_m=mat('chispa',(1,.62,.14),.2,0,e=42.0)
sp_me=B().box((.06,.02,.02),(0,0,0),sp_m,0).mesh('sp_b')
rq=random.Random(77)
SP_BOOM=[(inst(sp_me,'FX',None,(0,0,-90)),V((rq.uniform(-1,1),rq.uniform(-1,1),rq.uniform(.1,1.2))).normalized(),rq.uniform(7,26),rq.random())for _ in range(120)]

def quita_v():
    for n in SIM:
        for x in SIM[n][4]:x.location=(0,0,-900)
    for o,*_ in SP_BOOM:o.location=(0,0,-90)

def fire2(areas,t,k=1,smoke=1,seed=0,h=1.7,wind=(-.5,.25)):
    f=int(t*24);j=0
    for i,A in enumerate(areas[:8]):
        w=A[5]*k
        if w<.04:continue
        g=min(1.3,w)**.55;c=((A[0]+A[1])/2,(A[2]+A[3])/2,A[4]-.3);an=max(A[1]-A[0],A[3]-A[2])
        if smoke>.15 and'incendio'in SIM and j<4:
            sitio('incendio',j,f+j*47,c,8.2*g*(.78+.35*min(1,smoke)),pi+j*.16,.92);j+=1
            if'hoguera'in SIM and i<6:sitio('hoguera',i,f+i*29,(c[0],c[1],c[2]+.1),2.1*g,i*1.7,1.15)
        elif'hoguera'in SIM:
            al=2.0*h/1.7*g;sitio('hoguera',i,f+i*31,c,al,i*1.9,clamp(an/al*1.0,.85,1.6))
    if flash.data.energy==0 and areas:
        A=max(areas,key=lambda q_:q_[5]);flash.location=((A[0]+A[1])/2,(A[2]+A[3])/2-.6,A[4]+.55)
        flash.data.energy=2800*min(1.4,A[5]*k)*(1+.22*math.sin(t*23)+.12*math.sin(t*41))

nof0=mundo.nofire
def nof2():
    nof0();quita_v()
    flash.data.shadow_soft_size=.45

# Borrar DE VERDAD las 90 esferas grises del wreck (smk / smk.001 / smk.002!)
wr_obj=D.objects.get('wreck')
if wr_obj and wr_obj.type=='MESH':
    bm=bmesh.new();bm.from_mesh(wr_obj.data);smk_idx={i for i,mt in enumerate(wr_obj.data.materials)if mt and'smk'in mt.name}
    if smk_idx:
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in smk_idx and f.calc_center_median().x<5.8],context='FACES')
        bm.to_mesh(wr_obj.data)
    bm.free()
for o,*_ in mundo.DB:
    if o.type=='MESH'and o.data and o.data.materials:
        for i,mt in enumerate(o.data.materials):
            if mt and mt.name in('paint','steel'):o.data.materials[i]=m_['dsteel']

boom0=mundo.boom
def boom2(t,c=(2.4,0,3.4)):
    boom0(t,c)
    for x in mundo.EX:x[0].location=(0,0,-90)
    mundo.ring.location=(0,0,-90)
    if t>=0:
        # La chapa fina pierde velocidad antes que los fragmentos pesados.
        for j,(obj,direction,mass,spin) in enumerate(mundo.DB):
            size=.16+.64*mass**3
            obj.scale=(size,size*(.50+.50*spin),size)
            lag=.11*spin
            age=max(0,t-lag)
            drag=.36+1.6*(1-mass)
            travel=-math.expm1(-drag*age)/drag
            v=direction*(8+18*spin)
            v.z=abs(v.z)*.62+3+6*mass
            pos=V(c)+v*travel
            pos.z-=9.81*(age-travel)/drag
            if age==0:obj.scale=(.001,)*3
            if pos.z<.05:pos.z=.05
            obj.location=pos
            obj.rotation_euler=(j+travel*13*spin,j*.73+travel*9*mass,travel*5)
        flash.location=(c[0],c[1]-2.4,4.4)
        flash.data.energy=125000*math.exp(-t*7)+26000*math.exp(-t*1.6)
        flash.data.shadow_soft_size=2.2
        if 'explosion' in SIM:
            sitio('explosion',0,t*26+2,(c[0],c[1],.28),13.3,0,1.34,False)
        if 'incendio' in SIM and t>.06:
            rise=ease((t-.06)/.88)
            sitio('incendio',4,24+int(t*24),
                  (c[0]+.85*t,c[1]+.9,1.1+3.1*rise),
                  2+rise*11.8,pi+.21,.76,False)
        for o,d,v,a in SP_BOOM:
            u=max(0,t-a*.12)
            p=V(c)+d*(v*(1-math.exp(-1.6*u))/1.6)-V((0,0,4.9*u*u))
            if p.z<.05 or u<=0 or u>.55+a*.95:p.z=-90
            o.location=p;o.rotation_euler=d.to_track_quat('X','Z').to_euler();sc=clamp(1.2-u*.7,.2,1.3);o.scale=(sc*2.2,sc,sc)

for w in(planos,escena,mundo):
    for a_,b_ in(('fire',fire2),('nofire',nof2),('boom',boom2)):
        if hasattr(w,a_):setattr(w,a_,b_)
flash.visible_camera=False;flash.data.specular_factor=.30;flash.data.shadow_soft_size=.45;flash.data.color=(1,.38,.06)
for P in(*KD,)if GENTE else(*WK,MC,*KD,*FF,*PO):P[0].scale=(0,0,0)
for l in(key,fill,rim):l.data.energy*=.55

# ---------- ajustes por fotograma
fl_obj=D.objects.get('fl')
fl_orig=fl_obj.data.materials[0]if fl_obj and fl_obj.data.materials else m_['floor']

def curl_hand(rig,amount):
    bones=rig.pose.bones
    index=bones.get('index_01_l')
    pinky=bones.get('pinky_01_l')
    if not index or not pinky:return
    axis=(pinky.bone.head_local-index.bone.head_local).normalized()
    for name,bias in (('middle',.86),('ring',1),('pinky',1.08)):
        for i,angle in enumerate((.76,1.17,.54),1):
            gira(rig,f'{name}_{i:02}_l',Matrix.Rotation(angle*amount*bias,3,axis))

def reach_panel(rig,button,f):
    root=WK[0][0]
    root.location=(-1.51,-1.77,0)
    root.rotation_euler=(0,0,.12)
    press=ease((f-1624)/7)*ease((1660-f)/9)
    reach=ease((f-1591)/33)*ease((1692-f)/32)
    curl_hand(rig,.48+.52*reach)
    button.location.y+=.007*press
    gira(rig,'head',RX(-.21)@RZ3(.15))
    gira(rig,'upperarm_r',RX(-.05)@RY(-.46))
    gira(rig,'lowerarm_r',RX(-.18))
    gira(rig,'upperarm_l',RX(-1.18)@RY(.16))
    gira(rig,'lowerarm_l',RX(-.35))
    bones=rig.pose.bones
    bpy.context.view_layer.update()
    finger=[b for b in bones if 'index' in b.name.lower() and b.name.endswith('_l')]
    hand=bones.get('hand_l')
    if not hand:raise RuntimeError('Missing left hand in worker rig')
    tip=max(finger,key=lambda b:(b.tail-hand.head).length) if finger else hand
    target=rig.matrix_world.inverted()@(button.matrix_world@V((0,-.021,0))+
            V((-.07,-.16,-.50))*(1-reach))
    upper,lower=bones['upperarm_l'],bones['lowerarm_l']
    shoulder=upper.head.copy()
    a=(lower.head-shoulder).length
    b=(tip.tail-lower.head).length
    axis=(target-shoulder).normalized()
    distance=clamp((target-shoulder).length,abs(a-b)+.0001,a+b-.0001)
    along=(a*a-b*b+distance*distance)/(2*distance)
    pole=V((.45,0,-1))
    bend=(pole-axis*pole.dot(axis)).normalized()
    elbow=shoulder+axis*along+bend*math.sqrt(max(0,a*a-along*along))
    for bone,end,goal in ((upper,lower,elbow),(lower,tip,target)):
        start=bone.head.copy()
        vec=(end.head if bone==upper else end.tail)-start
        rot=vec.rotation_difference(goal-start).to_matrix().to_4x4()
        bone.matrix=Matrix.Translation(start)@rot@Matrix.Translation(-start)@bone.matrix
        bpy.context.view_layer.update()
    gap=(rig.matrix_world.to_3x3()@(target-tip.tail)).length
    print('R contact_mm',f,round(gap*1000,2),tip.name,flush=True)
    if press>.95 and (not finger or gap>.008):aviso('contact',f,gap)
    look((-2.34+.09*ease((f-1583)/115),-2.41,2.045),(-1.714,-1.34,1.871),53,3.8)

def dentro(f=0):
    es_macro=(not COL['SOLA'].hide_render)or(not COL['CAPAS'].hide_render)
    mul_w.inputs[1].default_value=1.0 if es_macro else 0.0
    if es_macro:
        bg.inputs[1].default_value=.42;key.data.energy=2200;fill.data.energy=220;rim.data.energy=2400
        if fl_obj:fl_obj.data.materials[0]=MACRO_BG
    else:
        if fl_obj:fl_obj.data.materials[0]=fl_orig
        key.data.energy=935;fill.data.energy=275;rim.data.energy=715
    if CNG_CAGE:CNG_CAGE.hide_render=not COL['T_cov'].hide_render
    h_=mundo.HB2
    if not COL['SOLA'].hide_render and h_.location.z>.5:
        cam.location.z+=.452-h_.location.z;h_.location.z=.452;h_.rotation_euler=(0,0,h_.rotation_euler.z+3.6)
    if not COL['CALLE'].hide_render:
        COL['CERCA'].hide_render=False
        cp=cam.location;rm=cam.rotation_euler.to_matrix().transposed()
        for o in COL['CERCA'].objects:
            rel=rm@(o.location-cp);dist=(o.location-cp).length
            tapa=(dist<16.0)or(cp.y<-7.0 and rel.z<0 and -rel.z<28.0 and abs(rel.x)<-rel.z*.95+8.5)
            o.hide_render=tapa
    # 01650 c_lever: mano izquierda del operario pulsando directamente el boton verde PACKER
    button=D.objects['packer_green']
    button.location=(-1.75,-1.315,1.93-3.45)
    if not 1583<=f<1698 and WK[0][0].name in GENTE:curl_hand(GENTE[WK[0][0].name],0)
    if 1583<=f<1698 and GENTE.get(WK[0][0].name):
        reach_panel(GENTE[WK[0][0].name],button,f)
    if 7464<=f<7586 and 'incendio' in SIM:
        sitio('incendio',4,f+33,(1.6,.6,3.55),9.2,pi+.35,1.14,True)
    # 06288 a_smoke: humo negro + llamas visibles saliendo de la tolva + postura natural cautelosa
    if 6166<=f<6308:
        if'incendio'in SIM:sitio('incendio',0,f+21,(-1.35,0,1.55),6.4,pi,.92,True)
        if'hoguera'in SIM:sitio('hoguera',0,f+17,(-1.25,-.1,1.35),1.9,.7,1.2,True)
        flash.location=(-1.3,-.5,2.0);flash.data.energy=2200
        a_=GENTE.get(WK[0][0].name)
        if a_:
            gira(a_,'spine_02',RX(-.06)@RZ3(.12));gira(a_,'upperarm_l',RX(-.18)@RY(.46));gira(a_,'upperarm_r',RX(-.12)@RY(-.46))
    # 06660 a_mail: cartero con postura natural mirando el incendio
    if 6632<=f<6708 and GENTE.get(MC[0].name):
        a_=GENTE[MC[0].name]
        gira(a_,'upperarm_l',RX(-.10)@RY(.46));gira(a_,'upperarm_r',RX(-.22)@RY(-.46));gira(a_,'lowerarm_r',RX(-.35))
    # 06900 a_fire: policias junto a su coche patrulla
    if 6799<=f<6910:
        for i,P in enumerate(PO):pp2(P,-14.8-i*1.1,4.6,-pi/2,None,(.1,.15))
    # 07500 a_roof: llamas claras lamiendo los 5 tanques CNG + columna de humo negro
    if 7464<=f<7586:
        if'incendio'in SIM:
            sitio('incendio',0,f+15,(-1.35,0,2.1),6.5,pi,.88,True)
            sitio('incendio',1,f+55,(1.45,.20,3.40),5.2,pi+.18,.85,True)
        if'hoguera'in SIM:
            sitio('hoguera',0,f+11,(1.45,-.15,3.55),2.2,.5,1.25,True)
            sitio('hoguera',1,f+37,(2.35,.15,3.55),2.0,2.1,1.15,True)
        flash.location=(1.6,-1.6,4.2);flash.data.energy=5200
    # 08380 a_boom: exposicion dramatica + bomberos agachados cubriendose
    if 142<=f<205 or 8340<=f<8400:
        intro=f<205
        elapsed=(f-(142 if intro else 8340))/24-(.45 if intro else .5)
        lift=ease((elapsed+.1)/.82)
        look((-18,-15,3.4) if intro else (-24,-15,4.2),
             (1.5,0,3.4+3.1*lift),27 if intro else 30,10,
             .19*math.exp(-max(0,elapsed)*3)*(elapsed>0),f)
    if 8340<=f<8400:
        bg.inputs[1].default_value=.34;sun.data.energy=.9
        for i,P in enumerate(FF+PO):
            a_=GENTE.get(P[0].name)
            if a_:
                gira(a_,'spine_02',RX(.38+.08*(i%3))@RZ3(.15*(1 if i%2 else-1)))
                gira(a_,'thigh_l',RX(-.45));gira(a_,'calf_l',RX(.65))
                gira(a_,'thigh_r',RX(-.35));gira(a_,'calf_r',RX(.55))
                gira(a_,'upperarm_l',RX(-.95)@RY(.30));gira(a_,'lowerarm_l',RX(-1.1))
                gira(a_,'upperarm_r',RX(-.75)@RY(-.32));gira(a_,'lowerarm_r',RX(-.95))
    for o,*_ in T.load+T.hop:
        if o.location.z>-50:
            o.location.y=clamp(o.location.y,-.76,.76)
            if o.location.x<.3 and COL['T_near'].hide_render is False:o.location.z=clamp(o.location.z,.98,2.95);o.location.x=max(o.location.x,-1.70)
            if o.location.x>0:o.location.z=clamp(o.location.z,1.42,3.10)

# ---------- motor de render
MOTOR=os.environ.get('MOTOR','BLENDER_EEVEE');SPP=int(os.environ.get('SPP','32'));S.render.engine=MOTOR
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(os.environ.get('EXPO','0.10'))
ee.use_raytracing=True;ee.ray_tracing_options.resolution_scale='2';ee.taa_render_samples=SPP;ee.volumetric_tile_size='4';ee.volumetric_samples=96;ee.use_volumetric_shadows=True;ee.volumetric_start=.5;ee.volumetric_end=70
S.render.use_motion_blur=True;S.render.motion_blur_shutter=.45

print('OBJ',len(D.objects),'caras',sum(len(m.polygons)for m in D.meshes),round(time.time()-t0,1),flush=True)
S.render.image_settings.file_format='PNG'

def key_mov(fr):
    mov=[T.root,mundo.FE,mundo.CMP,cam]+[x[0]for x in mundo.DB if x[0].location.z>-50]+[o for o in mundo.TANK if o.location.z>-50]+[o for o,*_ in SP_BOOM if o.location.z>-50]
    for o in mov:
        o.keyframe_insert('location',frame=fr);o.keyframe_insert('rotation_euler',frame=fr)

for f in map(int,AR[2].split(',')):
    start=next(a for _,a,b in TM if a<=f<b)
    S.render.use_motion_blur=f>start
    for obj in [T.root,mundo.FE,mundo.CMP,cam]+[x[0] for x in mundo.DB]+list(mundo.TANK)+[x[0] for x in SP_BOOM]:
        if obj.animation_data:
            action=obj.animation_data.action
            obj.animation_data_clear()
            if action and action.users==0:D.actions.remove(action)
    if f>start:
        S.frame_set(f-1);upd(f-1);dentro(f-1);key_mov(f-1)
    S.frame_set(f);upd(f);dentro(f);key_mov(f)
    fx=not COL['FX'].hide_render
    ee.volumetric_tile_size='2' if fx and rx>=1280 and (8340<=f<8460 or 142<=f<205) else '4'
    ee.volumetric_samples=96 if fx and rx>=1280 else 64
    ee.volumetric_end=56 if fx else 70
    t=time.time();S.render.filepath=OUT+'/%05d.png'%f
    bpy.ops.render.render(write_still=True);print('R',MOTOR,SPP,f,round(time.time()-t,1),flush=True)
