"""Habla con Blender a traves del conector real, mide tiempos y atiende ordenes en vivo."""
import asyncio, base64, json, os, socket, subprocess, sys, time
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SO = os.environ['SO']
ESCENA = os.path.abspath('camion/escena.py').replace('\\', '/')
OUT = os.path.abspath('salida'); os.makedirs(OUT, exist_ok=True)
TIEMPOS = {}

CARGAR = f"""
import sys, os
ruta = r'{ESCENA}'
sys.path.insert(0, os.path.dirname(ruta))
g = {{'__file__': ruta, '__name__': 'escena'}}
exec(compile(open(ruta).read(), ruta, 'exec'), g)
bpy.app.driver_namespace['E'] = g
n, a, b = g['TM'][0]
g['upd'](int(a + (b - a) * .5))
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.region_3d.view_perspective = 'CAMERA'
print('OBJETOS', len(bpy.data.objects), 'PLANOS', len(g['TM']), n)
"""


def git(*a):
    return subprocess.run(['git', *a], capture_output=True, text=True, timeout=60)


async def llama(s, etiqueta, tool, args):
    t = time.time()
    r = await s.call_tool(tool, args)
    seg = round(time.time() - t, 2)
    textos, imagen = [], None
    for c in r.content:
        if c.type == 'image':
            imagen = base64.b64decode(c.data)
        elif c.type == 'text':
            textos.append(c.text)
    if imagen:
        open(f'{OUT}/{etiqueta}.png', 'wb').write(imagen)
    TIEMPOS[etiqueta] = {'seg': seg, 'error': bool(r.isError), 'imagen': bool(imagen)}
    print(etiqueta, seg, 'ERROR' if r.isError else 'ok', ' '.join(textos)[:600], flush=True)
    return r, ' '.join(textos), imagen


async def prueba(s):
    print('HERRAMIENTAS', [t.name for t in (await s.list_tools()).tools], flush=True)
    await llama(s, 'cargar_camion', 'execute_blender_code', {'code': CARGAR})
    for i in (1, 2):
        for sombreado in ('solid', 'material', 'rendered'):
            await llama(s, f'ver_{sombreado}_{i}', 'look', {'mode': 'camera', 'shading': sombreado, 'max_size': 1280})
        await llama(s, f'cambio_{i}', 'execute_blender_code',
                    {'code': f"bpy.context.scene.view_settings.exposure = {0.2 + i / 10}; print('cambiado')"})


async def en_vivo(s, minutos):
    rama, resp = f'vivo-{SO}', f'res-{SO}'
    ultimo, fin = None, time.time() + minutos * 60
    print('EN VIVO', minutos, 'min', flush=True)
    while time.time() < fin:
        if git('fetch', '-q', '--depth', '1', 'origin', rama).returncode:
            await asyncio.sleep(3); continue
        orden = git('show', 'FETCH_HEAD:orden.json')
        if orden.returncode:
            await asyncio.sleep(3); continue
        o = json.loads(orden.stdout)
        if o['id'] == ultimo:
            await asyncio.sleep(2); continue
        ultimo = o['id']
        if o.get('fin'):
            break
        r, texto, _ = await llama(s, 'orden', 'execute_blender_code', {'code': o['code']})
        _, _, imagen = await llama(s, 'vista', 'look',
                                   {'mode': 'camera', 'shading': o.get('shading', 'material'), 'max_size': o.get('size', 960)})
        json.dump({'id': ultimo, 'texto': texto[:1500], 'orden': TIEMPOS['orden'], 'vista': TIEMPOS['vista']},
                  open(f'{OUT}/res.json', 'w'))
        # Publica resultado en una rama propia sin historia
        idx = dict(os.environ, GIT_INDEX_FILE=os.path.abspath('.idx-res'))
        def g(*a):
            return subprocess.run(['git', *a], capture_output=True, text=True, env=idx, timeout=60).stdout.strip()
        g('read-tree', '--empty')
        for nombre, ruta in (('res.json', f'{OUT}/res.json'), ('vista.png', f'{OUT}/vista.png')):
            if os.path.exists(ruta):
                g('update-index', '--add', '--cacheinfo', '100644', g('hash-object', '-w', ruta), nombre)
        commit = g('commit-tree', g('write-tree'), '-m', f'res {ultimo}')
        g('push', '-q', '-f', 'origin', f'{commit}:refs/heads/{resp}')


async def main():
    t = time.time()
    while True:
        try:
            socket.create_connection(('127.0.0.1', 9876), 1).close(); break
        except OSError:
            if time.time() - t > 180:
                sys.exit('Blender no abrio el conector')
            await asyncio.sleep(1)
    TIEMPOS['arranque_blender'] = {'seg': round(time.time() - t, 1)}
    params = StdioServerParameters(command='uvx', args=['mcp-for-blender==2.7.0'],
                                   env=dict(os.environ, DISABLE_TELEMETRY='true'))
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            try:
                await prueba(s)
            finally:
                json.dump(TIEMPOS, open(f'{OUT}/tiempos.json', 'w'), indent=1)
                print('TIEMPOS', json.dumps(TIEMPOS), flush=True)
            await en_vivo(s, float(os.environ.get('MINUTOS', '10')))


asyncio.run(main())
