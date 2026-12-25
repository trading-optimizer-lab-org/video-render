import json,sys,urllib.request as u,os
o=sys.argv[1];os.makedirs(o,exist_ok=True)
def g(x):return u.urlopen(u.Request(x,headers={'User-Agent':'generic-client'}),timeout=60).read()
for a in 'asphalt_02 concrete_pavement leafy_grass rusty_metal_02 metal_plate weathered_plank_siding grey_roof_01 painted_plaster_wall rusty_painted_metal'.split():
    try:
        f=json.loads(g('https://api.polyhaven.com/files/'+a))
        for k,s in(('Diffuse','d'),('nor_gl','n'),('Rough','r')):
            z=f[k]['2k']['jpg'];open(f'{o}/{a}_{s}.jpg','wb').write(g(z['url']))
        print(a,'ok')
    except Exception as e:print(a,repr(e))
for a in('kloofendal_48d_partly_cloudy_puresky','studio_small_09'):
    z=json.loads(g('https://api.polyhaven.com/files/'+a))['hdri']['2k']['hdr'];open(f'{o}/{a}.hdr','wb').write(g(z['url']));print(a,'ok')
