import sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import escena;from escena import *
PH=sys.argv[sys.argv.index('--')+1];OUT=sys.argv[sys.argv.index('--')+2]
def im(n,c):
    i=D.images.load(PH+'/'+n,check_existing=True)
    if not c:i.colorspace_settings.name='Non-Color'
    return i
def real(name,tex,size,tint=None,world=True,wear=0,coat=0,rough=None,norm=1,metal=None):
    M=D.materials.get(name)
    if not M:return print('falta',name)
    t=M.node_tree;b=t.nodes['Principled BSDF'];I=b.inputs;N=t.nodes.new;L=t.links.new;col=tuple(I['Base Color'].default_value)
    for s in('Base Color','Normal'):
        for l in list(I[s].links):t.links.remove(l)
    q=N('ShaderNodeNewGeometry').outputs['Position']if world else N('ShaderNodeTexCoord').outputs['Object']
    mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/size,)*3;L(q,mp.inputs[0])
    def T(s,c):
        x=N('ShaderNodeTexImage');x.image=im(tex+s,c);x.projection='BOX';x.projection_blend=.2;L(mp.outputs[0],x.inputs[0]);return x.outputs[0]
    d=T('_d.jpg',1);nm=N('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=norm;L(T('_n.jpg',0),nm.inputs['Color']);L(nm.outputs[0],I['Normal'])
    if wear:   # chapa pintada: suciedad y oxido en rincones y manchas
        ao=N('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.25;ao.samples=4
        no=N('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.2;no.inputs['Detail'].default_value=12;no.inputs['Roughness'].default_value=.68;L(N('ShaderNodeNewGeometry').outputs['Position'],no.inputs['Vector'])
        m=N('ShaderNodeMath');m.operation='MULTIPLY_ADD';L(ao.outputs['AO'],m.inputs[0]);m.inputs[1].default_value=-.45;m.inputs[2].default_value=.45
        a=N('ShaderNodeMath');a.operation='ADD';L(m.outputs[0],a.inputs[0]);L(no.outputs[0],a.inputs[1])
        r=N('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.60-wear*.1;r.color_ramp.elements[1].position=.78-wear*.1;L(a.outputs[0],r.inputs[0])
        x=N('ShaderNodeMixRGB');L(r.outputs[0],x.inputs[0]);x.inputs[1].default_value=col;L(d,x.inputs[2]);L(x.outputs[0],I['Base Color'])
        y=N('ShaderNodeMixRGB');L(r.outputs[0],y.inputs[0]);y.inputs[1].default_value=(rough or .3,)*3+(1,);y.inputs[2].default_value=(.85,)*3+(1,);L(y.outputs[0],I['Roughness']);I['Coat Weight'].default_value=coat
    else:
        if tint:x=N('ShaderNodeMixRGB');x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L(d,x.inputs[1]);x.inputs[2].default_value=(*tint,1);L(x.outputs[0],I['Base Color'])
        else:L(d,I['Base Color'])
        L(T('_r.jpg',0),I['Roughness'])
    if metal is not None:I['Metallic'].default_value=metal
real('asph','asphalt_02',3);real('conc','concrete_pavement',2.5);real('grass','leafy_grass',2)
for i,c in enumerate([(1.1,1,.85),(.6,.8,.95),(1,.55,.42),(1.2,1.2,1.15),(.8,.9,.68)]):real('hw%d'%i,'weathered_plank_siding',2.4,c)
for i in range(3):real('rf%d'%i,'grey_roof_01',3)
real('rust','rusty_metal_02',1.6,world=False,metal=.6)
for n in('paint','paint2','yel','wht','org'):real(n,'rusty_metal_02',1.5,world=False,wear=.8,coat=.3,rough=.32,norm=.12)
for n in('steel','dsteel'):real(n,'metal_plate',1.2,world=False,wear=1,rough=.38,norm=.3,metal=.85)
for n in('bagk','bagw'):   # plastico arrugado
    t=D.materials[n].node_tree
    for x in t.nodes:
        if x.type=='BUMP':x.inputs['Strength'].default_value=1;x.inputs['Distance'].default_value=.06
        if x.type=='TEX_NOISE':x.inputs['Detail'].default_value=8;x.inputs['Distortion'].default_value=1.8
MOTOR=os.environ.get('MOTOR','CYCLES');S.render.engine=MOTOR;c=S.cycles;P=bpy.context.preferences.addons['cycles'].preferences
for k in('METAL','CUDA'):
    try:P.compute_device_type=k;P.get_devices()
    except Exception:continue
    g=[d for d in P.devices if d.type==k]
    if g:
        for d in P.devices:d.use=d.type==k
        c.device='GPU';print('GPU',k,g[0].name);break
c.samples=int(os.environ.get('SPP','96'));c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;S.view_settings.look='AgX - Medium High Contrast'
S.eevee.use_raytracing=True;S.eevee.ray_tracing_options.resolution_scale=os.environ.get('RES_RAY','2')
if MOTOR!='CYCLES':S.eevee.taa_render_samples=c.samples
te=nt.nodes.new('ShaderNodeTexEnvironment');bg0=bg
for n,h,s in(('s_back','kloofendal_48d_partly_cloudy_puresky',.9),('c_squeeze','studio_small_09',.35),('t_bowl','studio_small_09',.35)):
    a,b_=[(a,b)for m,a,b in TM if m==n][0];upd((a+b_)//2);te.image=D.images.load(PH+'/'+h+'.hdr',check_existing=True)
    for l in list(bg.inputs[0].links):nt.links.remove(l)
    if n=='s_back':nt.links.new(te.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=s;sun.data.energy=3.2;sun.data.angle=.01
    else:
        lp=nt.nodes.new('ShaderNodeLightPath');mx=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);nt.links.new(te.outputs[0],mx.inputs[1]);mx.inputs[2].default_value=(.05,.08,.11,1);nt.links.new(mx.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=s
    for v in(1,2):   # la segunda vez ya no compila nada: es el tiempo real por imagen
        t=time.time();S.render.image_settings.file_format='PNG';S.render.filepath=OUT+'/'+MOTOR+str(c.samples)+'_'+n+'.png';bpy.ops.render.render(write_still=True);print('R',MOTOR,c.samples,n,v,round(time.time()-t,1),flush=True)
