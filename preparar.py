# Monta la escena del camion en un plano y la guarda (sin ventana), para abrirla despues con el conector
import bpy, os, sys
ruta = os.path.abspath('camion/escena.py')
sys.path.insert(0, os.path.dirname(ruta))
g = {'__file__': ruta, '__name__': 'escena'}
exec(compile(open(ruta).read(), ruta, 'exec'), g)
n, a, b = next(t for t in g['TM'] if t[0] == os.environ.get('PLANO', 'h_cut'))
g['upd'](int(a + (b - a) * float(os.environ.get('P', '.75'))))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('escena.blend'))
print('GUARDADO', n, len(bpy.data.objects), flush=True)
