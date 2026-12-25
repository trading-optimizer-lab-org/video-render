# video-render

A 3D animated short about how parcels travel through a sorting hub, written entirely in Python for Blender 5.3 (EEVEE).

- `escena.py` builds every model, light, camera and animation from code.
- The `render` workflow builds the project's output: it renders the frames and joins them into a silent video.

Run a few frames locally:

    PCT=40 SPP=8 blender -b --factory-startup -P escena.py -- out 0 1 36,440,760

Floor texture and HDRI: Poly Haven, CC0.
