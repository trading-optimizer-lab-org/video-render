"""V3 Concrete Mixer Truck — High-quality cutaway Cycles CPU scene (blender-calidad).
- Imports vinish.dev mixer-truck.glb (CC BY 4.0) for cab, chassis, 6 wheels, chute & drum frame.
- Replaces drum cutaway with thick-walled steel shell (dark brick-red cut rim, distinct from moving parts!)
  and TRUE drum-welded double-helix Archimedes spiral blades (ZERO central shaft!).
- Poly Haven 2K PBR (asphalt_02, metal_plate, rusty_metal_02) + urban_street_01_2k.hdr (0.22).
- Mustard thermal lighting: warm amber interior (260/190 W) + cool steel rim (300 W) + AgX Punchy.
- Modes:
    previews7 : 7 stills (wide, eye_level, orbit_45, closeup_material, frame_start, frame_mid, frame_end)
    range     : frames START..END at RES / SPP (for 16-Mac animatic & final render)
"""
import bpy, bmesh, math, os, random, sys, urllib.request
from mathutils import Vector, Matrix, Euler

D = bpy.data
FPS = 24
TOTAL_FRAMES = 192  # 8.0 s continuous loop (charge -> reverse discharge)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if len(argv) > 0 else "previews7"
OUT_DIR = os.path.abspath(argv[1] if len(argv) > 1 else "out_v3_mixer")
RES_STR = argv[2] if len(argv) > 2 else "640x360"
SPP = int(argv[3]) if len(argv) > 3 else 32
F_START = int(argv[4]) if len(argv) > 4 else 0
F_END = int(argv[5]) if len(argv) > 5 else TOTAL_FRAMES
RES_X, RES_Y = [int(x) for x in RES_STR.lower().split("x")]

os.makedirs(OUT_DIR, exist_ok=True)
ASSETS = os.path.abspath("assets_mixer")
os.makedirs(ASSETS, exist_ok=True)


def dl(url, name):
    p = os.path.join(ASSETS, name)
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        req = urllib.request.Request(url, headers={"User-Agent": "video-scene", "Referer": "https://vinish.dev/"})
        open(p, "wb").write(urllib.request.urlopen(req, timeout=90).read())
        print(f"DL {name} {os.path.getsize(p)} B", flush=True)
    return p


glb_path = dl("https://vinish-models.pages.dev/construction/mixer-truck.glb", "mixer-truck.glb")
hdri_path = dl("https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/urban_street_01_2k.hdr", "urban_street_01_2k.hdr")
PH = {
    "asph_diff": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_diff_2k.jpg",
    "asph_rough": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_rough_2k.jpg",
    "asph_nor": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_nor_gl_2k.jpg",
    "mp_diff": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_diff_2k.jpg",
    "mp_rough": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_rough_2k.jpg",
    "mp_nor": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_nor_gl_2k.jpg",
    "mp_metal": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_metal_2k.jpg",
    "rust_diff": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_diff_2k.jpg",
    "rust_rough": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_rough_2k.jpg",
    "rust_nor": "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_nor_gl_2k.jpg",
}
TEX = {k: dl(u, f"{k}.jpg") for k, u in PH.items()}

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

# Import GLB
bpy.ops.import_scene.gltf(filepath=glb_path)
bpy.context.view_layer.update()


def world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector(
        (max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))
    )


def load_img(path, colorspace="sRGB"):
    im = D.images.load(path, check_existing=True)
    im.colorspace_settings.name = colorspace
    return im


def make_pbr_mat(name, base_tint, metal=0.0, rough=0.45, clearcoat=0.0, diff=None, r_map=None, n_map=None, scale=2.0):
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_tint, 1.0)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = clearcoat
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if diff or r_map or n_map:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        if diff:
            tx = nt.nodes.new("ShaderNodeTexImage")
            tx.image = load_img(diff, "sRGB")
            tx.projection = "BOX"
            tx.projection_blend = 0.2
            nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 0.55
            mix.inputs[6].default_value = (*base_tint, 1.0)
            nt.links.new(tx.outputs["Color"], mix.inputs[7])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        if r_map:
            rx = nt.nodes.new("ShaderNodeTexImage")
            rx.image = load_img(r_map, "Non-Color")
            rx.projection = "BOX"
            rx.projection_blend = 0.2
            nt.links.new(mp.outputs["Vector"], rx.inputs["Vector"])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value = max(0.12, rough - 0.18)
            mr.inputs["To Max"].default_value = min(0.95, rough + 0.18)
            nt.links.new(rx.outputs["Color"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        if n_map:
            nx = nt.nodes.new("ShaderNodeTexImage")
            nx.image = load_img(n_map, "Non-Color")
            nx.projection = "BOX"
            nx.projection_blend = 0.2
            nt.links.new(mp.outputs["Vector"], nx.inputs["Vector"])
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nm.inputs["Strength"].default_value = 0.65
            nt.links.new(nx.outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


# Materials — STRICT distinct color coding (fixed vs moving!)
mat_asphalt = make_pbr_mat("Asphalt", (0.14, 0.15, 0.17), metal=0.0, rough=0.55, diff=TEX["asph_diff"], r_map=TEX["asph_rough"], n_map=TEX["asph_nor"], scale=0.22)
mat_chassis = make_pbr_mat("ChassisBlueSteel", (0.16, 0.22, 0.29), metal=0.82, rough=0.40, clearcoat=0.15, diff=TEX["mp_diff"], r_map=TEX["mp_rough"], n_map=TEX["mp_nor"], scale=1.4)
mat_cab = make_pbr_mat("CabCleanSlate", (0.72, 0.76, 0.80), metal=0.25, rough=0.30, clearcoat=0.8, r_map=TEX["mp_rough"], scale=1.0)
mat_drum_ext = make_pbr_mat("DrumSteelExt", (0.20, 0.26, 0.34), metal=0.86, rough=0.38, clearcoat=0.55, diff=TEX["mp_diff"], r_map=TEX["mp_rough"], n_map=TEX["mp_nor"], scale=1.3)
mat_drum_in = make_pbr_mat("DrumInnerWorn", (0.18, 0.19, 0.21), metal=0.72, rough=0.62, diff=TEX["rust_diff"], r_map=TEX["rust_rough"], n_map=TEX["rust_nor"], scale=1.8)
mat_cut_rim = make_pbr_mat("CutRimBrickRed", (0.58, 0.11, 0.08), metal=0.12, rough=0.35, clearcoat=0.3)  # FIXED cutaway frame
mat_blades = make_pbr_mat("BladesAmberMoving", (0.94, 0.60, 0.06), metal=0.88, rough=0.28, clearcoat=0.45, r_map=TEX["mp_rough"], n_map=TEX["mp_nor"], scale=2.2)  # MOVING helical blades
mat_tire = make_pbr_mat("TireRubber", (0.045, 0.048, 0.052), metal=0.0, rough=0.82, n_map=TEX["asph_nor"], scale=3.0)
mat_concrete = make_pbr_mat("WetConcrete", (0.36, 0.37, 0.35), metal=0.0, rough=0.42, clearcoat=0.28, diff=TEX["asph_diff"], r_map=TEX["asph_rough"], n_map=TEX["asph_nor"], scale=2.4)

# Compute truck grounding and drum center
orig_drum = D.objects.get("Drum")
all_meshes = [o for o in D.objects if o.type == "MESH"]
g_min_z = min(world_bbox(o)[0].z for o in all_meshes)
for r in [o for o in D.objects if o.parent is None]:
    r.location.z -= g_min_z
bpy.context.view_layer.update()

# Upgrade original truck materials & bevel subtle edges
for o in all_meshes:
    if o.name.startswith("Wheel"):
        o.data.materials.clear()
        o.data.materials.append(mat_tire)
    elif o.name == "Mixer_Truck":
        o.data.materials.clear()
        o.data.materials.append(mat_chassis)
    elif o.name == "Chute":
        o.data.materials.clear()
        o.data.materials.append(mat_drum_ext)
    # Add clean smooth shading
    for p in o.data.polygons:
        p.use_smooth = True

# Locate drum bounds in world space, then replace with precision thick-walled cutaway drum + WELDED double-helix blades!
d_min, d_max = world_bbox(orig_drum)
drum_center = (d_min + d_max) * 0.5
drum_len = (d_max.y - d_min.y) * 0.94
drum_rad_max = min(d_max.x - d_min.x, 2.35) * 0.48
print(f"DRUM BBOX min={d_min} max={d_max} center={drum_center} len={drum_len:.2f} R={drum_rad_max:.2f}", flush=True)

# Hide original closed Drum mesh (keep chassis/wheels/chute untouched)
orig_drum.hide_render = True
orig_drum.hide_viewport = True

# Drum tilt: standard transit mixer ~14 deg upward toward rear discharge mouth
TILT = math.radians(-14.0)
drum_pivot = D.objects.new("Hero_Drum_Pivot", None)
S.collection.objects.link(drum_pivot)
drum_pivot.location = (drum_center.x, drum_center.y, drum_center.z - 0.10)
drum_pivot.rotation_euler = (TILT, 0.0, 0.0)


def drum_profile_r(s: float) -> float:
    """s in [-1, 1]: -1 = front closed nose, +1 = rear open discharge mouth."""
    # Classic pear/double-cone mixer drum
    if s < -0.58:
        u = (s + 1.0) / 0.42
        return drum_rad_max * (0.34 + 0.66 * math.sin(u * math.pi * 0.5))
    elif s < 0.08:
        return drum_rad_max
    else:
        u = (s - 0.08) / 0.92
        return drum_rad_max * (1.0 - 0.48 * (u ** 1.12))


# Build STATIC cutaway shell (so camera ALWAYS sees cleanly inside!) — dark blue-steel outer, dark brick-red cut rim
def build_cutaway_shell(name, wall_t=0.055, segs_y=52, segs_a=48):
    bm = bmesh.new()
    # Keep back 225 degrees; leave front-facing 135 deg window open toward camera (+X side)
    a_start = math.radians(65.0)
    a_end = math.radians(300.0)
    rings_out = []
    rings_in = []
    for iy in range(segs_y + 1):
        s = -1.0 + 2.0 * (iy / segs_y)
        y = s * (drum_len * 0.5)
        ro = drum_profile_r(s)
        ri = max(0.08, ro - wall_t)
        r_out, r_in = [], []
        for ia in range(segs_a + 1):
            a = a_start + (a_end - a_start) * (ia / segs_a)
            r_out.append(bm.verts.new((math.cos(a) * ro, y, math.sin(a) * ro)))
            r_in.append(bm.verts.new((math.cos(a) * ri, y, math.sin(a) * ri)))
        rings_out.append(r_out)
        rings_in.append(r_in)

    # Outer & inner faces
    for iy in range(segs_y):
        for ia in range(segs_a):
            f_out = bm.faces.new((rings_out[iy][ia], rings_out[iy+1][ia], rings_out[iy+1][ia+1], rings_out[iy][ia+1]))
            f_out.material_index = 0
            f_out.smooth = True
            f_in = bm.faces.new((rings_in[iy][ia], rings_in[iy][ia+1], rings_in[iy+1][ia+1], rings_in[iy+1][ia]))
            f_in.material_index = 1
            f_in.smooth = True

    # Cutaway rim thickness faces (brick red!)
    for iy in range(segs_y):
        for ia_idx in (0, segs_a):
            if ia_idx == 0:
                f = bm.faces.new((rings_out[iy][0], rings_in[iy][0], rings_in[iy+1][0], rings_out[iy+1][0]))
            else:
                f = bm.faces.new((rings_out[iy][segs_a], rings_out[iy+1][segs_a], rings_in[iy+1][segs_a], rings_in[iy][segs_a]))
            f.material_index = 2
            f.smooth = False
    # Rear & front rims
    for ia in range(segs_a):
        f1 = bm.faces.new((rings_out[segs_y][ia], rings_out[segs_y][ia+1], rings_in[segs_y][ia+1], rings_in[segs_y][ia]))
        f1.material_index = 2
        f2 = bm.faces.new((rings_out[0][ia], rings_in[0][ia], rings_in[0][ia+1], rings_out[0][ia+1]))
        f2.material_index = 2

    # Front nose end cap (closed bulkhead)
    ctr = bm.verts.new((0.0, -drum_len * 0.5, 0.0))
    for ia in range(segs_a):
        f = bm.faces.new((ctr, rings_in[0][ia], rings_in[0][ia+1]))
        f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = D.objects.new(name, me)
    obj.data.materials.append(mat_drum_ext)  # 0
    obj.data.materials.append(mat_drum_in)   # 1
    obj.data.materials.append(mat_cut_rim)   # 2
    S.collection.objects.link(obj)
    obj.parent = drum_pivot
    return obj


shell_obj = build_cutaway_shell("Hero_Drum_Shell")

# Build ROTATING inner welded double-helix Archimedes spiral blades (ZERO central shaft!!)
spin_pivot = D.objects.new("Hero_Blade_Spinner", None)
S.collection.objects.link(spin_pivot)
spin_pivot.parent = drum_pivot


def build_helical_blades(name, turns=2.35, blade_h=0.34, thick=0.042, steps=180):
    bm = bmesh.new()
    for start_ang in (0.0, math.pi):  # Double-helix ribbons welded to inner drum wall!
        prev_ring = None
        for i in range(steps + 1):
            u = i / steps
            s = -0.92 + 1.88 * u
            y = s * (drum_len * 0.5)
            r_wall = drum_profile_r(s) - 0.06  # Flush slightly inside wall (no z-fighting)
            r_inner = max(0.26, r_wall - blade_h)  # WIDE OPEN HOLLOW CENTER -> NO SHAFT!
            a = start_ang + u * turns * 2.0 * math.pi
            dx, dz = math.cos(a), math.sin(a)
            # Tangent offset for plate thickness along drum axis
            v0 = bm.verts.new((dx * r_wall, y - thick * 0.5, dz * r_wall))
            v1 = bm.verts.new((dx * r_inner, y - thick * 0.5, dz * r_inner))
            v2 = bm.verts.new((dx * r_inner, y + thick * 0.5, dz * r_inner))
            v3 = bm.verts.new((dx * r_wall, y + thick * 0.5, dz * r_wall))
            ring = (v0, v1, v2, v3)
            if prev_ring is not None:
                for k in range(4):
                    nk = (k + 1) % 4
                    f = bm.faces.new((prev_ring[k], prev_ring[nk], ring[nk], ring[k]))
                    f.smooth = True
            prev_ring = ring
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = D.objects.new(name, me)
    obj.data.materials.append(mat_blades)
    S.collection.objects.link(obj)
    obj.parent = spin_pivot
    return obj


blades_obj = build_helical_blades("Hero_Spiral_Blades")

# Subtle wet steel reinforcement hoops around exterior shell (visual detail!)
for s_pos in (-0.55, 0.08, 0.62):
    r_hoop = drum_profile_r(s_pos) + 0.02
    bpy.ops.mesh.primitive_torus_add(
        major_radius=r_hoop, minor_radius=0.042, major_segments=48, minor_segments=12,
        location=(0, s_pos * drum_len * 0.5, 0), rotation=(math.pi * 0.5, 0, 0)
    )
    hoop = bpy.context.active_object
    hoop.name = f"Drum_Hoop_{s_pos:.2f}"
    hoop.data.materials.clear()
    hoop.data.materials.append(mat_chassis)
    hoop.parent = drum_pivot
    for p in hoop.data.polygons:
        p.use_smooth = True

# Tumbling concrete slurry chunks at bottom of hollow drum
rng = random.Random(42)
conc_grp = D.objects.new("Concrete_Mass", None)
S.collection.objects.link(conc_grp)
conc_grp.parent = drum_pivot
for k in range(32):
    s = rng.uniform(-0.72, 0.45)
    r_lim = max(0.28, drum_profile_r(s) - 0.36)
    ang = rng.uniform(math.radians(-130), math.radians(-50))
    px = math.cos(ang) * r_lim * rng.uniform(0.65, 1.0)
    pz = math.sin(ang) * r_lim * rng.uniform(0.65, 1.0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(0.11, 0.22), location=(px, s * drum_len * 0.5, pz))
    bl = bpy.context.active_object
    bl.scale = (rng.uniform(0.8, 1.4), rng.uniform(0.7, 1.3), rng.uniform(0.6, 1.1))
    bl.data.materials.append(mat_concrete)
    bl.parent = conc_grp
    for p in bl.data.polygons:
        p.use_smooth = True

# Animate blades spinning forward (charge/mix), pausing, reversing (discharge!)
spin_pivot.rotation_mode = "XYZ"
spin_pivot.rotation_euler = (0.0, 0.0, 0.0)
spin_pivot.keyframe_insert("rotation_euler", frame=0)
spin_pivot.rotation_euler = (0.0, math.radians(360.0 * 1.1), 0.0)
spin_pivot.keyframe_insert("rotation_euler", frame=108)
spin_pivot.rotation_euler = (0.0, math.radians(360.0 * 1.02), 0.0)
spin_pivot.keyframe_insert("rotation_euler", frame=120)
spin_pivot.rotation_euler = (0.0, math.radians(360.0 * 0.15), 0.0)
spin_pivot.keyframe_insert("rotation_euler", frame=TOTAL_FRAMES)

# Dark satin asphalt studio floor (no distracting toy buildings!)
bpy.ops.mesh.primitive_plane_add(size=80.0, location=(0, 0, 0))
floor = bpy.context.active_object
floor.name = "Asphalt_Floor"
floor.data.materials.append(mat_asphalt)

# World HDRI attenuated (Mustard mood)
world = D.worlds.new("MustardWorld")
S.world = world
world.use_nodes = True
wn = world.node_tree
wn.nodes.clear()
wout = wn.nodes.new("ShaderNodeOutputWorld")
bg = wn.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.22
env = wn.nodes.new("ShaderNodeTexEnvironment")
env.image = load_img(hdri_path, "Linear Rec.709")
wn.links.new(env.outputs["Color"], bg.inputs["Color"])
wn.links.new(bg.outputs["Background"], wout.inputs["Surface"])

# Thermal Contrast Lights (amber inside hollow drum + cool blue rim outside!)
def add_area(name, loc, target, energy, color, size_x, size_y):
    ld = D.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "RECTANGLE"
    ld.size = size_x
    ld.size_y = size_y
    lo = D.objects.new(name, ld)
    S.collection.objects.link(lo)
    lo.location = loc
    direction = Vector(target) - Vector(loc)
    lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lo


dc = drum_pivot.location
add_area("Warm_Interior_Front", (dc.x + 1.9, dc.y - 1.1, dc.z + 0.5), (dc.x - 0.3, dc.y - 0.6, dc.z), 310.0, (1.0, 0.72, 0.36), 1.6, 1.0)
add_area("Warm_Interior_Rear", (dc.x + 1.8, dc.y + 1.4, dc.z + 0.7), (dc.x - 0.2, dc.y + 0.9, dc.z + 0.2), 260.0, (1.0, 0.68, 0.32), 1.5, 0.9)
add_area("Cool_Rim_Back", (dc.x - 4.5, dc.y + 3.2, dc.z + 4.8), (dc.x, dc.y, dc.z), 420.0, (0.55, 0.76, 1.0), 4.0, 2.2)
add_area("Soft_Key_Side", (dc.x + 6.5, dc.y + 3.5, dc.z + 3.2), (dc.x, dc.y - 0.3, dc.z - 0.4), 380.0, (0.86, 0.91, 1.0), 3.6, 2.4)

# Camera helper
cam_data = D.cameras.new("Cam")
cam_data.lens = 45.0
cam_data.sensor_width = 36.0
cam = D.objects.new("Cam", cam_data)
S.collection.objects.link(cam)
S.camera = cam


def aim_cam(loc, target, lens=45.0):
    cam.location = Vector(loc)
    cam_data.lens = lens
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# Cycles + AgX Punchy + OIDN Normal/Albedo
S.render.engine = "CYCLES"
S.cycles.device = "CPU"
S.cycles.samples = SPP
S.cycles.use_adaptive_sampling = True
S.cycles.adaptive_threshold = 0.035
S.cycles.use_denoising = True
S.cycles.denoiser = "OPENIMAGEDENOISE"
S.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
S.cycles.max_bounces = 6
S.cycles.diffuse_bounces = 3
S.cycles.glossy_bounces = 3
S.render.resolution_x = RES_X
S.render.resolution_y = RES_Y
S.render.resolution_percentage = 100
S.render.fps = FPS
S.render.image_settings.file_format = "PNG"
S.render.use_motion_blur = True
S.render.motion_blur_shutter = 0.45

S.view_settings.view_transform = "AgX"
try:
    S.view_settings.look = "AgX - Punchy"
except Exception:
    pass
S.view_settings.exposure = 0.15

if MODE == "previews7":
    views = [
        ("wide", (dc.x + 8.8, dc.y + 4.8, 3.2), (dc.x, dc.y - 0.2, dc.z - 0.2), 38.0, 48),
        ("eye_level", (dc.x + 7.2, dc.y + 2.8, 1.65), (dc.x, dc.y - 0.3, 1.5), 42.0, 48),
        ("orbit_45", (dc.x + 5.8, dc.y - 4.4, 3.5), (dc.x, dc.y, dc.z), 42.0, 48),
        ("closeup_material", (dc.x + 3.2, dc.y + 0.4, dc.z + 0.6), (dc.x - 0.1, dc.y - 0.1, dc.z + 0.0), 50.0, 48),
        ("frame_start", (dc.x + 6.8, dc.y + 2.2, 2.7), (dc.x, dc.y, dc.z), 45.0, 0),
        ("frame_mid", (dc.x + 6.2, dc.y + 1.6, 2.55), (dc.x, dc.y, dc.z), 47.0, 96),
        ("frame_end", (dc.x + 6.6, dc.y + 2.6, 2.65), (dc.x, dc.y, dc.z), 45.0, 185),
    ]
    for vname, loc, tgt, lens, fr in views:
        S.frame_set(fr)
        aim_cam(loc, tgt, lens)
        S.render.filepath = os.path.join(OUT_DIR, f"{vname}.png")
        bpy.ops.render.render(write_still=True)
        print(f"PREVIEW OK {vname}.png (frame {fr})", flush=True)
else:
    for fr in range(F_START, min(F_END, TOTAL_FRAMES)):
        u = fr / max(1, TOTAL_FRAMES - 1)
        loc = (dc.x + 6.9 - 0.8 * math.sin(u * math.pi), dc.y + 2.4 - 1.0 * math.sin(u * math.pi), 2.72 - 0.2 * math.sin(u * math.pi))
        aim_cam(loc, (dc.x, dc.y, dc.z + 0.05), 45.0 + 3.0 * math.sin(u * math.pi))
        S.frame_set(fr)
        S.render.filepath = os.path.join(OUT_DIR, f"f_{fr:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"F {fr:04d}", flush=True)
