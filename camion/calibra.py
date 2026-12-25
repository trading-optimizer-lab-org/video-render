# Ficha de cada simulacion: que eje es arriba y como se ve
import bpy,sys,glob,os,math
from mathutils import Vector as V
import openvdb as vdb,numpy as np
A,O=sys.argv[sys.argv.index('--')+1:][:2];bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
for n in('fuego','hoguera','explosion'):
    F=sorted(glob.glob(f'{A}/vdb/{n}/*.vdb'),key=lambda s:int(''.join(c for c in s.split('_')[-1]if c.isdigit())))
    for q in(.15,.5,.85):
        g=vdb.read(F[int(len(F)*q)],'flames');a,b=g.evalActiveVoxelBoundingBox();d=np.zeros([y-x+1 for x,y in zip(a,b)],'f');g.copyToArray(d,ijk=a);w0=g.transform.indexToWorld(a);w1=g.transform.indexToWorld(b)
        print('FICHA',n,q,d.shape,'max',round(float(d.max()),2),'mundo',[round(x,1)for x in(*w0,*w1)],'perfil',[[round(float(x.sum()/max(1e-6,d.sum())),2)for x in np.array_split(np.moveaxis(d,k,0),5)]for k in range(3)],flush=True)
