# Crea humanos con ropa y esqueleto (MPFB, datos CC0) y los guarda en personas.blend. Uso: blender -b -P personas.py -- <carpeta assets> <salida>
import bpy,sys,os,glob,math,traceback
A,O=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
f=lambda s,n:next(iter(sorted(glob.glob(f'{A}/{s}/**/{n}',recursive=True))),None)
for s in('clothes','skins','hair','eyes','eyebrows'):print('LISTA',s,sorted(os.path.basename(x)for x in glob.glob(f'{A}/{s}/**/*.mh*',recursive=True)if x.endswith(('.mhclo','.mhmat')))[:90],flush=True)
P={'obrero':dict(g=1,age=.55,mus=.62,w=.58,skin='middleage_caucasian_male*.mhmat',ropa=['male_worksuit01.mhclo','shoes02.mhclo'],pelo='short02.mhclo'),
 'cartero':dict(g=1,age=.5,mus=.5,w=.5,skin='young_african_male*.mhmat',ropa=['male_casualsuit04.mhclo','shoes01.mhclo'],pelo='short04.mhclo'),
 'bombero':dict(g=1,age=.5,mus=.75,w=.6,skin='young_caucasian_male*.mhmat',ropa=['male_worksuit01.mhclo','shoes04.mhclo'],pelo='short01.mhclo')}
for i,(n,p)in enumerate(P.items()):
    try:
        m=dict(gender=p['g'],age=p['age'],muscle=p['mus'],weight=p['w'],proportions=.6,height=.55,cupsize=.5,firmness=.5,race=dict(asian=.0,caucasian=.0 if n=='cartero'else 1.0,african=1.0 if n=='cartero'else .0))
        b=H.create_human(macro_detail_dict=m);r=H.add_builtin_rig(b,'game_engine');sk=f('skins',p['skin'])
        if sk:H.set_character_skin(sk,b,skin_type='GAMEENGINE')
        for s,c,t in[('eyes','low-poly.mhclo','Eyes'),('eyebrows','eyebrow00*.mhclo','Eyebrows'),('hair',p['pelo'],'Hair')]+[('clothes',c,'Clothes')for c in p['ropa']]:
            x=f(s,c)
            if x:
                try:H.add_mhclo_asset(x,b,asset_type=t,subdiv_levels=0,material_type='GAMEENGINE')
                except Exception as e:print('FALLO',n,c,repr(e)[:200],flush=True)
            else:print('NO ESTA',s,c,flush=True)
        c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c)
        L=[r]+[o for o in bpy.data.objects if o.parent==r or(o.parent and o.parent.parent==r)]
        for o in L:
            for k in list(o.users_collection):k.objects.unlink(o)
            c.objects.link(o)
        r.name=n;r.location.x=i*1.2;print('HECHO',n,[(o.name,o.type,[round(v,2)for v in o.dimensions])for o in L],flush=True)
        if i==0:print('HUESOS',[x.name for x in r.data.bones][:70],flush=True)
    except Exception:print('FALLO',n,traceback.format_exc()[-500:],flush=True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=O+'/personas.blend',compress=True)
S=bpy.context.scene;S.render.engine='BLENDER_EEVEE';S.render.resolution_x=1600;S.render.resolution_y=1000;w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1)
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=3;l.rotation_euler=(.8,.2,.5);S.collection.objects.link(l);k=bpy.data.objects.new('c',bpy.data.cameras.new('c'));k.location=(1.2,-4.6,1.1);k.rotation_euler=(math.pi/2,0,0);S.collection.objects.link(k);S.camera=k;S.render.filepath=O+'/personas.png';bpy.ops.render.render(write_still=True)
