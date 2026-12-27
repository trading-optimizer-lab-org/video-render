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


# Materials — STRICT distinct color coding (fixed vs moving!), ZERO diamond-plate on smooth tubes/chutes!
mat_asphalt = make_pbr_mat("Asphalt", (0.10, 0.11, 0.13), metal=0.0, rough=0.50, diff=TEX["asph_diff"], r_map=TEX["asph_rough"], n_map=TEX["asph_nor"], scale=0.22)
mat_chassis = make_pbr_mat("ChassisBlueSteel", (0.10, 0.13, 0.17), metal=0.68, rough=0.44, clearcoat=0.22, r_map=TEX["rust_rough"], n_map=TEX["rust_nor"], scale=1.2)
mat_chute = make_pbr_mat("ChuteGalvanized", (0.34, 0.38, 0.42), metal=0.88, rough=0.34, clearcoat=0.12, r_map=TEX["rust_rough"], n_map=TEX["rust_nor"], scale=1.6)
mat_drum_ext = make_pbr_mat("DrumSteelExt", (0.15, 0.25, 0.38), metal=0.84, rough=0.30, clearcoat=0.68, r_map=TEX["rust_rough"], n_map=TEX["rust_nor"], scale=1.1)
mat_drum_in = make_pbr_mat("DrumInnerWorn", (0.10, 0.11, 0.13), metal=0.86, rough=0.44, r_map=TEX["rust_rough"], n_map=TEX["rust_nor"], scale=2.2)
mat_cut_rim = make_pbr_mat("CutRimBrickRed", (0.17, 0.020, 0.016), metal=0.04, rough=0.64, clearcoat=0.0)  # FIXED cutaway frame (deep saturated brick red under AgX)
mat_blades = make_pbr_mat("BladesAmberMoving", (0.86, 0.49, 0.045), metal=0.76, rough=0.36, clearcoat=0.18)  # MOVING clean satin amber blades (ZERO stretched striations)
mat_wheel_rim = make_pbr_mat("WheelRimBrushed", (0.56, 0.60, 0.64), metal=0.92, rough=0.24, clearcoat=0.25)
mat_cab_glass = make_pbr_mat("CabGlassDark", (0.02, 0.035, 0.055), metal=0.1, rough=0.06, clearcoat=1.0)
mat_tire = make_pbr_mat("TireRubber", (0.048, 0.052, 0.056), metal=0.0, rough=0.84, n_map=TEX["asph_nor"], scale=3.2)
mat_concrete = make_pbr_mat("WetConcrete", (0.20, 0.21, 0.20), metal=0.0, rough=0.50, clearcoat=0.30, diff=TEX["asph_diff"], r_map=TEX["asph_rough"], n_map=TEX["asph_nor"], scale=3.0)
mat_gravel = make_pbr_mat("ConcreteGravel", (0.18, 0.18, 0.17), metal=0.0, rough=0.82, n_map=TEX["asph_nor"], scale=4.2)

# Lower normal strength on painted steel so there is subtle machined realism, not coarse noise
for m in (mat_chassis, mat_chute, mat_drum_ext, mat_drum_in):
    for node in m.node_tree.nodes:
        if node.type == "NORMAL_MAP":
            node.inputs["Strength"].default_value = 0.16
# Reduce specular washout on brick-red rim so it stays deeply saturated under interior lights
for node in mat_cut_rim.node_tree.nodes:
    if node.type == "BSDF_PRINCIPLED" and "Specular IOR Level" in node.inputs:
        node.inputs["Specular IOR Level"].default_value = 0.22
for m in (mat_concrete, mat_gravel):
    for node in m.node_tree.nodes:
        if node.type == "NORMAL_MAP":
            node.inputs["Strength"].default_value = 0.90

# Compute truck grounding and drum center
orig_drum = D.objects.get("Drum")
all_meshes = [o for o in D.objects if o.type == "MESH"]
g_min_z = min(world_bbox(o)[0].z for o in all_meshes)
for r in [o for o in D.objects if o.parent is None]:
    r.location.z -= g_min_z
bpy.context.view_layer.update()

# Upgrade original truck materials, smooth shading & add brushed-steel wheel hubs + lug nuts!
for o in all_meshes:
    if o.name.startswith("Wheel"):
        o.data.materials.clear()
        o.data.materials.append(mat_tire)
        wmin, wmax = world_bbox(o)
        wc = (wmin + wmax) * 0.5
        wr = (wmax.z - wmin.z) * 0.5
        # Add uniform high-contrast dark recessed steel rim + brushed bezel ring + 8 proud lug nuts on ALL camera-facing (+X) wheels
        if wc.x > 0.0:
            x_face = wmax.x + 0.012
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=wr * 0.56, depth=0.036, location=(x_face, wc.y, wc.z), rotation=(0, math.pi * 0.5, 0))
            rim = bpy.context.active_object
            rim.name = f"{o.name}_Rim"
            rim.data.materials.append(mat_chassis)
            bpy.ops.mesh.primitive_torus_add(major_radius=wr * 0.55, minor_radius=0.022, major_segments=32, minor_segments=10, location=(x_face + 0.016, wc.y, wc.z), rotation=(0, math.pi * 0.5, 0))
            bez = bpy.context.active_object
            bez.name = f"{o.name}_Bezel"
            bez.data.materials.append(mat_wheel_rim)
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=wr * 0.21, depth=0.075, location=(x_face + 0.024, wc.y, wc.z), rotation=(0, math.pi * 0.5, 0))
            hub = bpy.context.active_object
            hub.name = f"{o.name}_Hub"
            hub.data.materials.append(mat_drum_ext)
            for li in range(8):
                la = 2.0 * math.pi * li / 8.0
                ly = wc.y + math.cos(la) * wr * 0.36
                lz = wc.z + math.sin(la) * wr * 0.36
                bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.025, depth=0.048, location=(x_face + 0.034, ly, lz), rotation=(0, math.pi * 0.5, 0))
                nut = bpy.context.active_object
                nut.name = f"{o.name}_Lug{li}"
                nut.data.materials.append(mat_wheel_rim)
    elif o.name == "Mixer_Truck":
        o.data.materials.clear()
        o.data.materials.append(mat_chassis)
    elif o.name == "Chute":
        o.data.materials.clear()
        o.data.materials.append(mat_chute)
        cmin, cmax = world_bbox(o)
        # Add solid hinge pivot bracket joining hopper rear lip directly to chute top (eliminates floating gap!)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=((cmin.x + cmax.x) * 0.5, cmin.y + 0.08, cmax.z + 0.06))
        piv = bpy.context.active_object
        piv.name = "Chute_Hinge_Bracket"
        piv.scale = (0.48, 0.36, 0.34)
        piv.data.materials.append(mat_chassis)
        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.075, depth=0.58, location=((cmin.x + cmax.x) * 0.5, cmin.y + 0.14, cmax.z - 0.04), rotation=(0, math.pi * 0.5, 0))
        pin = bpy.context.active_object
        pin.name = "Chute_Hinge_Pin"
        pin.data.materials.append(mat_wheel_rim)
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

# Drum tilt: standard transit mixer ~13.5 deg UPWARD toward rear discharge mouth (+Y)!
TILT = math.radians(13.5)
drum_pivot = D.objects.new("Hero_Drum_Pivot", None)
S.collection.objects.link(drum_pivot)
drum_pivot.location = (drum_center.x, drum_center.y, drum_center.z + 0.18)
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


def build_helical_blades(name, turns=2.35, blade_h=0.33, thick=0.036, steps=360):
    bm = bmesh.new()
    for start_ang in (0.0, math.pi):  # Double-helix ultra-smooth curved steel ribbons welded to inner drum wall!
        prev_ring = None
        for i in range(steps + 1):
            u = i / steps
            s = -0.82 + 1.56 * u  # Terminates cleanly inside rear mouth (zero leak beneath hopper/chute!)
            y = s * (drum_len * 0.5)
            r_wall = drum_profile_r(s) - 0.088  # Strictly inside inner shell radius so red cut rim stays unbroken!
            r_inner = max(0.30, r_wall - blade_h)  # WIDE OPEN HOLLOW CENTER -> NO SHAFT!
            a = start_ang + u * turns * 2.0 * math.pi
            dx, dz = math.cos(a), math.sin(a)
            v0 = bm.verts.new((dx * r_wall, y - thick * 0.5, dz * r_wall))
            v1 = bm.verts.new((dx * r_inner, y - thick * 0.5, dz * r_inner))
            v2 = bm.verts.new((dx * r_inner, y + thick * 0.5, dz * r_inner))
            v3 = bm.verts.new((dx * r_wall, y + thick * 0.5, dz * r_wall))
            ring = (v0, v1, v2, v3)
            if prev_ring is not None:
                for k in range(4):
                    nk = (k + 1) % 4
                    f = bm.faces.new((prev_ring[k], prev_ring[nk], ring[nk], ring[k]))
                    f.smooth = True  # Ultra-smooth continuous steel ribbon (zero vertical facet striping!)
            prev_ring = ring
        bm.faces.new((prev_ring[0], prev_ring[1], prev_ring[2], prev_ring[3]))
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

# Apply live Animagraffs cutaway clip shader to moving blades so they NEVER cross the open front window or brick-red rim!
nt_b = mat_blades.node_tree
out_b = next(n for n in nt_b.nodes if n.type == "OUTPUT_MATERIAL")
bsdf_b = next(n for n in nt_b.nodes if n.type == "BSDF_PRINCIPLED")
tc_b = nt_b.nodes.new("ShaderNodeTexCoord")
tc_b.object = shell_obj  # Fixed drum shell local coords: cutaway open window is angle in [-60 deg, +65 deg]
sep_b = nt_b.nodes.new("ShaderNodeSeparateXYZ")
nt_b.links.new(tc_b.outputs["Object"], sep_b.inputs["Vector"])
atan_b = nt_b.nodes.new("ShaderNodeMath")
atan_b.operation = "ARCTAN2"
nt_b.links.new(sep_b.outputs["Z"], atan_b.inputs[0])
nt_b.links.new(sep_b.outputs["X"], atan_b.inputs[1])
gt_b = nt_b.nodes.new("ShaderNodeMath")
gt_b.operation = "GREATER_THAN"
gt_b.inputs[1].default_value = math.radians(-58.0)
lt_b = nt_b.nodes.new("ShaderNodeMath")
lt_b.operation = "LESS_THAN"
lt_b.inputs[1].default_value = math.radians(63.0)
and_b = nt_b.nodes.new("ShaderNodeMath")
and_b.operation = "MULTIPLY"
nt_b.links.new(atan_b.outputs["Value"], gt_b.inputs[0])
nt_b.links.new(atan_b.outputs["Value"], lt_b.inputs[0])
nt_b.links.new(gt_b.outputs["Value"], and_b.inputs[0])
nt_b.links.new(lt_b.outputs["Value"], and_b.inputs[1])
transp_b = nt_b.nodes.new("ShaderNodeBsdfTransparent")
mix_cut = nt_b.nodes.new("ShaderNodeMixShader")
nt_b.links.new(and_b.outputs["Value"], mix_cut.inputs["Fac"])
nt_b.links.new(bsdf_b.outputs["BSDF"], mix_cut.inputs[1])
nt_b.links.new(transp_b.outputs["BSDF"], mix_cut.inputs[2])
nt_b.links.new(mix_cut.outputs["Shader"], out_b.inputs["Surface"])

# Cutaway-matched exterior steel reinforcement arc hoops (NEVER cross the open window!)
def build_arc_hoop(name, s_pos, minor_r=0.036, a_start_deg=65.0, a_end_deg=300.0, segs_a=44, segs_m=10):
    bm = bmesh.new()
    y_c = s_pos * drum_len * 0.5
    R = drum_profile_r(s_pos) + 0.022
    a0, a1 = math.radians(a_start_deg), math.radians(a_end_deg)
    rings = []
    for ia in range(segs_a + 1):
        a = a0 + (a1 - a0) * (ia / segs_a)
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for im in range(segs_m):
            phi = 2.0 * math.pi * (im / segs_m)
            rc = R + math.cos(phi) * minor_r
            yy = y_c + math.sin(phi) * minor_r
            ring.append(bm.verts.new((ca * rc, yy, sa * rc)))
        rings.append(ring)
    for ia in range(segs_a):
        for im in range(segs_m):
            nm = (im + 1) % segs_m
            f = bm.faces.new((rings[ia][im], rings[ia+1][im], rings[ia+1][nm], rings[ia][nm]))
            f.material_index = 0
            f.smooth = True
    f_cap0 = bm.faces.new(rings[0][::-1])
    f_cap0.material_index = 1
    f_cap1 = bm.faces.new(rings[-1])
    f_cap1.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = D.objects.new(name, me)
    obj.data.materials.append(mat_chassis)
    obj.data.materials.append(mat_cut_rim)
    S.collection.objects.link(obj)
    obj.parent = drum_pivot
    return obj


for s_pos in (-0.55, 0.08, 0.62):
    build_arc_hoop(f"Drum_ArcHoop_{s_pos:.2f}", s_pos)

# Contoured wet concrete slurry bed conforming strictly inside lower curved drum wall (NO giant plastic spheres!)
def build_concrete_bed(name, ny=52, na=28):
    bm = bmesh.new()
    rng_b = random.Random(17)
    s0, s1 = -0.82, 0.56
    # Angled fill along lower interior arc (-138 deg to -52 deg, slight climb matching clockwise mixing!)
    a0, a1 = math.radians(-140.0), math.radians(-48.0)
    top_grid = []
    bot_grid = []
    for iy in range(ny + 1):
        u = iy / ny
        s = s0 + (s1 - s0) * u
        y = s * drum_len * 0.5
        r_wall = drum_profile_r(s) - 0.068
        # Fill level tapers naturally down toward the open mouth
        depth_fac = 0.28 + 0.16 * (1.0 - u)
        t_row, b_row = [], []
        for ia in range(na + 1):
            v = ia / na
            a = a0 + (a1 - a0) * v
            # Organic slump ripples across the wet concrete surface
            ripple = 0.032 * math.sin(u * 19.0 + v * 7.0) + 0.022 * math.cos(u * 11.0 - v * 12.0)
            edge_fade = math.sin(v * math.pi)
            end_fade = math.sin(u * math.pi) ** 0.35
            z_top = math.sin(a0) * r_wall * 0.72 + (1.0 - edge_fade) * (-0.18) + ripple * edge_fade
            # Blend from wall contact down into sculpted horizontal wet pool (tilted subtly!)
            px = math.cos(a) * r_wall * 0.96
            pz_bot = math.sin(a) * r_wall
            pz_top = pz_bot + max(0.03, depth_fac * r_wall * (0.45 + 0.55 * edge_fade) * end_fade + ripple * edge_fade)
            t_row.append(bm.verts.new((px, y, pz_top)))
            b_row.append(bm.verts.new((px, y, pz_bot)))
        top_grid.append(t_row)
        bot_grid.append(b_row)
    for iy in range(ny):
        for ia in range(na):
            ft = bm.faces.new((top_grid[iy][ia], top_grid[iy+1][ia], top_grid[iy+1][ia+1], top_grid[iy][ia+1]))
            ft.smooth = True
            fb = bm.faces.new((bot_grid[iy][ia], bot_grid[iy][ia+1], bot_grid[iy+1][ia+1], bot_grid[iy+1][ia]))
            fb.smooth = True
    for iy in range(ny):
        bm.faces.new((top_grid[iy][0], bot_grid[iy][0], bot_grid[iy+1][0], top_grid[iy+1][0]))
        bm.faces.new((top_grid[iy][na], top_grid[iy+1][na], bot_grid[iy+1][na], bot_grid[iy][na]))
    for ia in range(na):
        bm.faces.new((top_grid[0][ia], top_grid[0][ia+1], bot_grid[0][ia+1], bot_grid[0][ia]))
        bm.faces.new((top_grid[ny][ia], bot_grid[ny][ia], bot_grid[ny][ia+1], top_grid[ny][ia+1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = D.objects.new(name, me)
    obj.data.materials.append(mat_concrete)
    S.collection.objects.link(obj)
    obj.parent = drum_pivot
    return obj


conc_bed = build_concrete_bed("Concrete_Slurry_Bed")
conc_bed.location = (0.0, 0.0, 0.0)
# Subtle damp-concrete sway (never balloons past red cut rim!)
conc_bed.rotation_mode = "XYZ"
for fr, ang in ((0, 0.0), (54, 1.4), (108, 1.8), (120, 0.0), (TOTAL_FRAMES, -1.2)):
    conc_bed.rotation_euler = (0.0, math.radians(ang), 0.0)
    conc_bed.keyframe_insert("rotation_euler", frame=fr)

# Tiny matte gravel/aggregate flecks parented DIRECTLY to conc_bed so they stay glued across every frame!
rng = random.Random(42)
conc_grp = D.objects.new("Concrete_Aggregate", None)
S.collection.objects.link(conc_grp)
conc_grp.parent = conc_bed
for k in range(72):
    s = rng.uniform(-0.76, 0.48)
    u = (s + 0.82) / 1.38
    r_wall = drum_profile_r(s) - 0.068
    a = rng.uniform(math.radians(-128), math.radians(-58))
    v = (a - math.radians(-140)) / math.radians(92)
    edge_fade = max(0.0, math.sin(v * math.pi))
    end_fade = max(0.0, math.sin(u * math.pi)) ** 0.35
    px = math.cos(a) * r_wall * 0.94
    pz = math.sin(a) * r_wall + (0.28 + 0.16 * (1.0 - u)) * r_wall * (0.45 + 0.55 * edge_fade) * end_fade + 0.012
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(0.024, 0.058), location=(px, s * drum_len * 0.5, pz))
    bl = bpy.context.active_object
    bl.scale = (rng.uniform(0.8, 1.4), rng.uniform(0.7, 1.3), rng.uniform(0.5, 0.9))
    bl.rotation_euler = (rng.uniform(0, 3.1), rng.uniform(0, 3.1), rng.uniform(0, 3.1))
    bl.data.materials.append(mat_gravel)
    bl.parent = conc_grp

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

# Dark reflective side window glass inset cleanly onto camera-facing cab face (+X)
mt_min, mt_max = world_bbox(D.objects["Mixer_Truck"])
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(mt_max.x - 0.16, mt_min.y + 0.92, mt_max.z - 0.92))
win_s = bpy.context.active_object
win_s.name = "Cab_Side_Window"
win_s.scale = (0.05, 0.72, 0.62)
win_s.data.materials.append(mat_cab_glass)

# Wide seamless curved dark-slate studio cyclorama sweep (zero panel seams or top-right cutoff!)
bm_cyc = bmesh.new()
cyc_pts = []
for k in range(14):
    x = 34.0 - k * 3.0
    cyc_pts.append((x, 0.0))
for k in range(1, 40):
    ang = (k / 39.0) * (math.pi * 0.5)
    x = -8.0 - math.sin(ang) * 10.0
    z = (1.0 - math.cos(ang)) * 10.0
    cyc_pts.append((x, z))
cyc_pts.append((-18.0, 34.0))
rows = []
for x, z in cyc_pts:
    rows.append([bm_cyc.verts.new((x, -95.0, z)), bm_cyc.verts.new((x, 95.0, z))])
for i in range(len(rows) - 1):
    f = bm_cyc.faces.new((rows[i][0], rows[i+1][0], rows[i+1][1], rows[i][1]))
    f.smooth = True
bmesh.ops.recalc_face_normals(bm_cyc, faces=bm_cyc.faces)
me_cyc = D.meshes.new("Studio_Cyclorama")
bm_cyc.to_mesh(me_cyc)
bm_cyc.free()
floor = D.objects.new("Studio_Cyclorama", me_cyc)
floor.data.materials.append(mat_asphalt)
S.collection.objects.link(floor)

# World HDRI attenuated for metal reflections + clean dark-slate studio background for camera rays!
world = D.worlds.new("MustardWorld")
S.world = world
world.use_nodes = True
wn = world.node_tree
wn.nodes.clear()
wout = wn.nodes.new("ShaderNodeOutputWorld")
bg_env = wn.nodes.new("ShaderNodeBackground")
bg_env.inputs["Strength"].default_value = 0.26
env = wn.nodes.new("ShaderNodeTexEnvironment")
env.image = load_img(hdri_path, "Linear Rec.709")
wn.links.new(env.outputs["Color"], bg_env.inputs["Color"])

# Clean dark slate studio gradient matching 2D cards (#0D1117 -> #162231 horizon glow)
bg_cam = wn.nodes.new("ShaderNodeBackground")
bg_cam.inputs["Strength"].default_value = 1.0
tc_w = wn.nodes.new("ShaderNodeTexCoord")
sep = wn.nodes.new("ShaderNodeSeparateXYZ")
ramp = wn.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.0
ramp.color_ramp.elements[0].color = (0.015, 0.022, 0.036, 1.0)
ramp.color_ramp.elements[1].position = 0.35
ramp.color_ramp.elements[1].color = (0.005, 0.008, 0.014, 1.0)
wn.links.new(tc_w.outputs["Generated"], sep.inputs["Vector"])
wn.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
wn.links.new(ramp.outputs["Color"], bg_cam.inputs["Color"])

lp = wn.nodes.new("ShaderNodeLightPath")
mix_bg = wn.nodes.new("ShaderNodeMixShader")
wn.links.new(lp.outputs["Is Camera Ray"], mix_bg.inputs["Fac"])
wn.links.new(bg_env.outputs["Background"], mix_bg.inputs[1])
wn.links.new(bg_cam.outputs["Background"], mix_bg.inputs[2])
wn.links.new(mix_bg.outputs["Shader"], wout.inputs["Surface"])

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
add_area("Warm_Interior_Front", (dc.x + 1.10, dc.y - 1.00, dc.z + 0.52), (dc.x - 0.35, dc.y - 0.55, dc.z - 0.22), 165.0, (1.0, 0.72, 0.36), 1.4, 0.8)
add_area("Warm_Interior_Rear", (dc.x + 1.05, dc.y + 1.10, dc.z + 0.70), (dc.x - 0.25, dc.y + 0.70, dc.z - 0.08), 145.0, (1.0, 0.68, 0.32), 1.3, 0.8)
add_area("Cool_Rim_Back", (dc.x - 4.8, dc.y + 3.4, dc.z + 5.0), (dc.x, dc.y, dc.z), 480.0, (0.52, 0.76, 1.0), 4.2, 2.4)
add_area("Soft_Key_Side", (dc.x + 7.2, dc.y + 3.8, dc.z + 3.4), (dc.x, dc.y - 0.2, dc.z - 0.4), 410.0, (0.86, 0.91, 1.0), 3.8, 2.6)
add_area("Cab_Front_Fill", (dc.x + 4.8, dc.y - 6.0, dc.z + 1.7), (dc.x, dc.y - 2.6, 1.3), 260.0, (0.76, 0.85, 1.0), 3.2, 2.0)
add_area("Lower_Tire_Fill", (dc.x + 8.5, dc.y + 0.5, 0.9), (dc.x, dc.y, 0.6), 180.0, (0.72, 0.82, 0.96), 4.5, 1.2)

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
        ("wide", (dc.x + 12.8, dc.y + 6.0, 3.8), (dc.x, dc.y + 0.1, 1.9), 34.0, 48),
        ("eye_level", (dc.x + 11.8, dc.y + 2.2, 2.0), (dc.x, dc.y + 0.1, 1.95), 35.0, 48),
        ("orbit_45", (dc.x + 10.6, dc.y - 6.8, 4.4), (dc.x, dc.y + 0.0, 1.95), 34.0, 48),
        ("closeup_material", (dc.x + 4.6, dc.y + 0.3, dc.z + 0.45), (dc.x - 0.1, dc.y - 0.2, dc.z - 0.15), 42.0, 48),
        ("frame_start", (dc.x + 11.8, dc.y + 3.6, 3.2), (dc.x, dc.y + 0.1, 1.9), 35.0, 0),
        ("frame_mid", (dc.x + 11.2, dc.y + 2.6, 3.0), (dc.x, dc.y + 0.1, 1.9), 36.0, 96),
        ("frame_end", (dc.x + 11.6, dc.y + 3.2, 3.1), (dc.x, dc.y + 0.1, 1.9), 35.0, 185),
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
        loc = (dc.x + 11.8 - 0.8 * math.sin(u * math.pi), dc.y + 3.6 - 1.2 * math.sin(u * math.pi), 3.2 - 0.22 * math.sin(u * math.pi))
        aim_cam(loc, (dc.x, dc.y + 0.1, 1.9), 35.0 + 1.5 * math.sin(u * math.pi))
        S.frame_set(fr)
        S.render.filepath = os.path.join(OUT_DIR, f"f_{fr:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"F {fr:04d}", flush=True)
