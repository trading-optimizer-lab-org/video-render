import sys,os,json,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from planos import *
t0=time.time();FPS=24;TM=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tiempos.json')))
HIDE_ALL=[c for n,c in COL.items()];cur=[None,None,0]
def upd(f):
    for n,a,b_ in TM:
        if a<=f<b_:break
    gr,e,ca,lit,fn=SH[n]
    if cur[0]!=n:
        near_reset()
        for i,(r,l)in enumerate(SB):r.location=(-30+i*7.5,5.6,.08);r.rotation_euler=(0,0,0)
        for o,a_,rr,yy,rot,uu,k in T.hop:o.scale=(k,)*3
        for o in T.pr:o.scale=(1,1,1)
        cur[0]=n
    for c in HIDE_ALL:c.hide_render=True
    for g in gr:COL[g].hide_render=False
    COL['FX'].hide_render='FX'not in gr
    if ca is not None and'T'in gr:T.cut_(ca);COL['T_cut'].hide_render=not ca
    env(e);nofire();tags_off();T.root.location.z=0;d=(b_-a)/FPS;u=(f-a)/FPS;
    if cur[1]!=n:
        cur[1]=n;y=[];z=[]
        for w in(0,1):fn(d*w,w,d);y.append(cam.location.y);z.append(cam.location.z)
        cur[2]=min(y)<-6 or max(z)>4.5;nofire();tags_off();T.root.location.z=0
        if n in('a_boom','a_boom2'):COL['RUINA'].hide_render=n=='a_boom'
    COL['CERCA'].hide_render=cur[2]or'CALLE'not in gr
    fn(u,u/d,d)
    if 'T'in gr:
        for o in T.pr:o.hide_render='T_cov'in gr
        if ca is False:
            for o,*_ in T.load:
                if o.location.x>.8:o.location.z=-90   # caja cerrada: que nada asome por la chapa
    return n
rx,ry=map(int,os.environ.get('RES','1920x1080').split('x'))
S.render.resolution_x,S.render.resolution_y=rx,ry;S.view_settings.view_transform='AgX';S.view_settings.look=os.environ.get('LOOK','AgX - Punchy');S.view_settings.exposure=.35;S.render.engine='BLENDER_EEVEE';ee=S.eevee
ee.taa_render_samples=int(os.environ.get('SPP','8'));ee.use_raytracing=os.environ.get('RAY','0')=='1';ee.ray_tracing_options.resolution_scale='4';S.render.use_persistent_data=True;S.render.fps=FPS
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:];out=os.path.abspath(A[0]);os.makedirs(out,exist_ok=True);print('OBJ',len(D.objects),round(time.time()-t0,1),flush=True)
    if os.environ.get('TAGS'):
        J={}
        for f in range(TM[-1][2]):
            upd(f)
            if TL:J[f]=[list(x)for x in TL]
        json.dump(J,open(out+'/tags.json','w'));print('T tags',len(J),round(time.time()-t0,1))
    elif os.environ.get('VIDEO'):
        I=S.render.image_settings;I.media_type='VIDEO';I.file_format='FFMPEG';F=S.render.ffmpeg;F.format='MPEG4';F.codec='H264';F.constant_rate_factor='PERC_LOSSLESS';F.ffmpeg_preset='GOOD';F.gopsize=24;F.audio_codec='NONE';S.render.use_file_extension=False
        tv=[time.time()]
        def pre(sc,*_):upd(sc.frame_current)
        def post(sc,*_):print('T',sc.frame_current,round(time.time()-tv[0],2),flush=True);tv[0]=time.time()
        bpy.app.handlers.frame_change_pre.append(pre);bpy.app.handlers.render_post.append(post)
        if 0:pass
        for q_ in os.environ['VIDEO'].split(','):a,b_=map(int,q_.split(':'));S.frame_start=a;S.frame_end=b_-1;S.render.filepath=out+'/%05d.mp4'%a;bpy.ops.render.render(animation=True)
    else:
        S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=90;P=[float(x)for x in A[2].split(',')]if len(A)>2 else[.5];W=A[1].split(',')if len(A)>1 and A[1]!='-'else None
        for i,(n,a,b_)in enumerate(TM):
            if W and n not in W:continue
            for p in P:
                f=min(b_-1,int(a+(b_-a)*p))
                try:upd(f)
                except Exception as x:
                    import traceback;print('FALLO',n,traceback.format_exc()[-300:],flush=True);continue
                t=time.time();S.render.filepath=out+'/%03d_%s_%02d.jpg'%(i,n,p*100);bpy.ops.render.render(write_still=True);print('R',n,round(time.time()-t,2),flush=True);json.dump(TL,open(S.render.filepath[:-3]+'json','w'))
