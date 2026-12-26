import bpy, os

# Instala y activa el conector dentro de Blender con ventana (se autoarranca en el puerto 9876)
bpy.ops.preferences.addon_install(filepath=os.path.abspath('addon.py'))
bpy.ops.preferences.addon_enable(module='addon')
print('CONECTOR ACTIVO', flush=True)
