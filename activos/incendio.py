# Simula un incendio con humo negro y viento (Mantaflow) y lo deja como VDB. Uso: blender -b -P incendio.py -- <salida> <resolucion> <fotogramas>
import bpy,sys,os,time
O,RS,NF=sys.argv[sys.argv.index('--')+1:][:3];RS=int(RS);NF=int(NF);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.frame_start=1;S.frame_end=NF;S.render.fps=24
bpy.ops.mesh.primitive_cube_add(size=1,location=(1.2,0,4.5));d=bpy.context.object;d.scale=(7,5,9);bpy.ops.object.transform_apply(scale=True,location=False)
d.modifiers.new('f','FLUID').fluid_type='DOMAIN';D=d.modifiers['f'].domain_settings;D.domain_type='GAS';D.resolution_max=RS;D.cache_directory=O;D.cache_type='ALL';D.cache_data_format='OPENVDB';D.openvdb_cache_compress_type='BLOSC' if 'BLOSC' in D.bl_rna.properties['openvdb_cache_compress_type'].enum_items else D.openvdb_cache_compress_type;D.cache_frame_start=1;D.cache_frame_end=NF
D.use_adaptive_domain=True;D.adapt_margin=6;D.vorticity=.18;D.alpha=.7;D.beta=1.6;D.burning_rate=.55;D.flame_smoke=1.6;D.flame_vorticity=.7;D.flame_ignition=1.4;D.flame_max_temp=2.6;D.use_dissolve_smoke=True;D.dissolve_speed=130;D.cfl_condition=4
for i,(x,y,r)in enumerate(((0,0,.55),(.5,.45,.35),(-.4,-.4,.4),(.3,-.5,.3))):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r,location=(x,y,.45),subdivisions=3);o=bpy.context.object;o.modifiers.new('f','FLUID').fluid_type='FLOW';F=o.modifiers['f'].flow_settings;F.flow_type='BOTH';F.flow_behavior='INFLOW';F.fuel_amount=1.1;F.density=.6;F.smoke_color=(.05,.05,.05);F.use_initial_velocity=True;F.velocity_coord=(0,0,.5)
    t=bpy.data.textures.new('n','CLOUDS');t.noise_scale=.35;F.use_texture=True;F.noise_texture=t;F.texture_offset=0;F.keyframe_insert('texture_offset',frame=1);F.texture_offset=6;F.keyframe_insert('texture_offset',frame=NF)
bpy.ops.object.effector_add(type='WIND',location=(-4,0,3),rotation=(0,1.45,0));bpy.context.object.field.strength=1.1;bpy.context.object.field.flow=.2
bpy.ops.object.effector_add(type='TURBULENCE',location=(0,0,4));bpy.context.object.field.strength=1.6;bpy.context.object.field.size=1.2
bpy.context.view_layer.objects.active=d;d.select_set(True);t=time.time();print('BAKE',bpy.ops.fluid.bake_all(),round(time.time()-t),flush=True)
