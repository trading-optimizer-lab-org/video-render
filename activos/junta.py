# Descarga modelos, texturas y simulaciones de uso libre y los deja en ph/ y vdb/ para guardarlos en una release
import json,os,re,base64,subprocess,urllib.request as u
UA={'User-Agent':'Mozilla/5.0 (generic-client)'}
def g(x):return u.urlopen(u.Request(x,headers=UA),timeout=120).read()
os.makedirs('ph',exist_ok=True);os.makedirs('vdb',exist_ok=True)
def w(p,d):os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(d)
def intenta(n,f):
    try:f();print('ok',n,flush=True)
    except Exception as e:print('FALLO',n,repr(e)[:200],flush=True)
def tex(a):
    f=json.loads(g('https://api.polyhaven.com/files/'+a))
    for k,s in(('Diffuse','d'),('nor_gl','n'),('Rough','r')):w(f'ph/{a}_{s}.jpg',g(f[k]['2k']['jpg']['url']))
def hdr(a):w(f'ph/{a}.hdr',g(json.loads(g('https://api.polyhaven.com/files/'+a))['hdri']['2k']['hdr']['url']))
def mod(a):
    z=json.loads(g('https://api.polyhaven.com/files/'+a))['gltf']['1k']['gltf'];w(f'ph/{a}/{a}.gltf',g(z['url']))
    for k,v in z['include'].items():
        assert '..' not in k;w(f'ph/{a}/{k}',g(v['url']))
for a in'asphalt_02 concrete_pavement leafy_grass rusty_metal_02 metal_plate concrete_floor_worn_001 rusty_painted_metal brown_mud_leaves_01'.split():intenta(a,lambda:tex(a))
for a in'kloofendal_48d_partly_cloudy_puresky kloppenheim_06_puresky autoshop_01 suburban_garden'.split():intenta(a,lambda:hdr(a))
for a in'trashbag grass_medium_01 fire_hydrant island_tree_02 jacaranda_tree'.split():intenta(a,lambda:mod(a))
V='https://models.vinish.dev/'
for a in'houses/family-house houses/bungalow houses/victorian-house houses/townhouses trees/oak-tree trees/autumn-maple trees/birch-tree realistic-cars/executive-sedan realistic-cars/luxury-suv realistic-cars/hot-hatchback realistic-cars/sport-sedan street/stop-sign'.split():intenta(a,lambda:w('ph/'+a.split('/')[-1]+'.glb',g(V+a+'.glb')))
intenta('truck',lambda:w('ph/truck.glb',g('https://vinish-models.pages.dev/garbage-and-street-cleaning/rear-loader-truck.glb')))
w('ph/CREDITS.txt',b'Poly Haven assets: CC0. Truck, cars, houses, trees and signs by vinish.dev, CC BY 4.0. VDB simulations by JangaFX, CC0.\n')
M='https://www.mediafire.com/file/'
def mf(n,p):
    h=g(M+p+'/file').decode('utf8','replace');m=re.search(r'https://download[^"\']+\.mediafire\.com/[^"\']+',h);x=m.group(0)if m else base64.b64decode(re.search(r'data-scrambled-url="([^"]+)"',h).group(1)).decode()
    f='tmp_'+n+os.path.splitext(p)[1];subprocess.run(['curl','-fsSL','--retry','3','-o',f,x],check=True);os.makedirs('vdb/'+n);subprocess.run(['bsdtar','-xf',f,'-C','vdb/'+n],check=True);os.remove(f)
    for r,_,F in os.walk('vdb/'+n):
        v=sorted(k for k in F if k.endswith('.vdb'))
        if v:print(n,r,len(v),v[0],round(sum(os.path.getsize(r+'/'+k)for k in v)/1e6),'MB',flush=True)
for n,p in(('fuego','j9yvua10nfvhkvu/Fire_01.rar'),('hoguera','9xx9icyomy2txv7/SmallCampfireVDB.zip'),('explosion','r8dmk4hr8ea0gmm/Gasoline_Explosion_01.rar'),('humo','1luvuum7gf4urxt/IndustrialChimneySmokeVDB.zip')):intenta(n,lambda:mf(n,p))
