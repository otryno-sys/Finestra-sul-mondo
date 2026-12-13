#!/usr/bin/env python3
"""Finestra sul mondo — blockout Blender del torrente Nure — revisione v3.1.

Ricostruisce in Blender (non in Three.js) il paesaggio della fotografia
di riferimento: riva ghiaiosa diagonale, torrente, parete alberata
sinistra, sponda destra, profondita' del bosco e ampio cielo portrait.

Coordinate Blender: X destra, Y avanti (direzione di sguardo), Z alto.
Camera portrait fissa; azimut/pitch/FOV sono proprieta' configurabili.
Sole/Luna: dischi segnaposto per la posizione artistica; le luci
rappresentano la posizione astronomica reale (preset giorno/tramonto/notte
ai frame 1/100/200). Astronomia runtime: FaroAstronomy + adattatore,
a cura dell'integrazione Android (Antigravity).

Uso:
  blender -b --python build_nure_blockout.py -- [--no-render]
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

ROOT = Path(__file__).resolve().parents[2]
TEXTURES = ROOT / "assets" / "textures"
RENDER = "--no-render" not in sys.argv
rng = random.Random(20261213)

# Calibrazione iniziale (configurabile, non definitiva)
OBSERVER_LAT = 44.9589608
OBSERVER_LON = 9.7330609
CAMERA_AZIMUTH_DEG = 202.5
CAMERA_PITCH_DEG = -4.0
VERTICAL_FOV_DEG = 72.0


def shoreline_x(y):
    """Linea di riva diagonale: primo piano a destra, convergenza centrale."""
    return 4.6 - y * 0.085 + math.sin(y * 0.11) * 0.55


def river_width(y):
    """Larghezza del torrente rastremata con la distanza, come in foto."""
    return max(8.5, 15.5 - max(0.0, y) * 0.085)


# ---------------------------------------------------------------- materiali
def principled(name, color, roughness=0.95, alpha=1.0, texture=None,
               vertex_colors=False, emission=None, emission_strength=0.0,
               double_side=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = not double_side
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 1.0:
        mat.surface_render_method = 'BLENDED'
    base = bsdf.inputs["Base Color"]
    base.default_value = (*color, 1.0)
    if texture:
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(TEXTURES / texture))
        tex.extension = 'REPEAT'
        mat.node_tree.links.new(tex.outputs["Color"], base)
        if "alpha" in texture:
            # Alpha clip: esporta alphaMode=MASK, alphaCutoff=0.45 in glTF
            clip = mat.node_tree.nodes.new("ShaderNodeMath")
            clip.operation = 'GREATER_THAN'
            clip.inputs[1].default_value = 0.45
            mat.node_tree.links.new(tex.outputs["Alpha"], clip.inputs[0])
            mat.node_tree.links.new(clip.outputs["Value"], bsdf.inputs["Alpha"])
        elif alpha < 1.0:
            mat.node_tree.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
            mat.surface_render_method = 'BLENDED'
    if vertex_colors:
        vc = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"
        mix = mat.node_tree.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = 'MULTIPLY'
        mix.inputs["Fac"].default_value = 1.0
        if texture:
            mat.node_tree.links.new(tex.outputs["Color"], mix.inputs["Color1"])
        else:
            mix.inputs["Color1"].default_value = (*color, 1.0)
        mat.node_tree.links.new(vc.outputs["Color"], mix.inputs["Color2"])
        mat.node_tree.links.new(mix.outputs["Color"], base)
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


# ---------------------------------------------------------------- mesh utils
class MeshBuilder:
    def __init__(self):
        self.verts, self.faces, self.uvs, self.colors = [], [], [], []

    def add_quad(self, corners, color=(1, 1, 1)):
        i = len(self.verts)
        self.verts.extend(corners)
        self.faces.append((i, i + 1, i + 2, i + 3))
        self.uvs.extend([(0, 0), (1, 0), (1, 1), (0, 1)])
        self.colors.extend([color] * 4)

    def add_card(self, center, width, height, yaw=0.0, tilt=0.0, color=(1, 1, 1)):
        cx, cy, cz = center
        dx, dy = math.cos(yaw) * width / 2, math.sin(yaw) * width / 2
        lean = math.sin(tilt) * height / 2
        corners = [
            (cx - dx, cy - dy - lean, cz - height / 2),
            (cx + dx, cy + dy - lean, cz - height / 2),
            (cx + dx, cy + dy + lean, cz + height / 2),
            (cx - dx, cy - dy + lean, cz + height / 2),
        ]
        self.add_quad(corners, color)

    def build(self, name, material, smooth=False):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        mesh.update()
        uv = mesh.uv_layers.new(name="UVMap")
        for loop in mesh.loops:
            uv.data[loop.index].uv = self.uvs[loop.vertex_index]
        col = mesh.color_attributes.new(name="Col", type='FLOAT_COLOR', domain='POINT')
        for i, c in enumerate(self.colors):
            col.data[i].color = c if len(c) == 4 else (*c, 1.0)
        if smooth:
            for poly in mesh.polygons:
                poly.use_smooth = True
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        if material:
            obj.data.materials.append(material)
        return obj


def tint(hue_shift=0.0, light=1.0):
    base = (0.82 + rng.random() * 0.3, 0.88 + rng.random() * 0.24, 0.72 + rng.random() * 0.26)
    return tuple(min(1.25, c * light) for c in base)


def water_vertex_alpha(mat):
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    vc = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    mul = mat.node_tree.nodes.new("ShaderNodeMath")
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = 0.72
    mat.node_tree.links.new(vc.outputs["Alpha"], mul.inputs[0])
    mat.node_tree.links.new(mul.outputs["Value"], bsdf.inputs["Alpha"])


# ---------------------------------------------------------------- scena
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene["observer_lat"] = OBSERVER_LAT
scene["observer_lon"] = OBSERVER_LON
scene["camera_azimuth_deg"] = CAMERA_AZIMUTH_DEG
scene["note"] = "Blockout Nure: azimut/pitch/FOV configurabili, calibrazione verticale non definitiva"

gravel_mat = principled("Mat_Gravel", (1, 1, 1), texture="gravel_albedo_v31.png", vertex_colors=True)
water_mat = principled("Mat_RiverWater", (0.30, 0.46, 0.42), roughness=0.32, alpha=0.72, vertex_colors=True, double_side=True)
trunk_mat = principled("Mat_Trunks", (0.32, 0.24, 0.17), roughness=1.0, vertex_colors=True)
foliage_mat = principled("Mat_FoliageAlpha", (1, 1, 1), texture="foliage_alpha_v31.png",
                         vertex_colors=True, double_side=True)
grass_mat = principled("Mat_GrassAlpha", (1, 1, 1), texture="grass_alpha_v31.png",
                       vertex_colors=True, double_side=True)
rock_mat = principled("Mat_Rocks", (0.55, 0.53, 0.48), roughness=0.97, vertex_colors=True)
water_vertex_alpha(water_mat)
# D-07: mappa normale procedurale per la luce sul torrente
_bsdf = next(n for n in water_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
_ntex = water_mat.node_tree.nodes.new("ShaderNodeTexImage")
_ntex.image = bpy.data.images.load(str(TEXTURES / "water_normal_v31.png"))
_ntex.image.colorspace_settings.name = 'Non-Color'
_ntex.extension = 'REPEAT'
_nmap = water_mat.node_tree.nodes.new("ShaderNodeNormalMap")
_nmap.inputs["Strength"].default_value = 0.55
water_mat.node_tree.links.new(_ntex.outputs["Color"], _nmap.inputs["Color"])
water_mat.node_tree.links.new(_nmap.outputs["Normal"], _bsdf.inputs["Normal"])
hill_mat = principled("Mat_DistantHills", (0.36, 0.46, 0.36), roughness=1.0, vertex_colors=True)

# Terreno / riva ghiaiosa
terrain = MeshBuilder()
NX, NY = 45, 49
X0, X1, Y0, Y1 = -55, 55, -18, 100
grid = {}
for j in range(NY):
    y = Y0 + (Y1 - Y0) * j / (NY - 1)
    for i in range(NX):
        x = X0 + (X1 - X0) * i / (NX - 1)
        shore = shoreline_x(y)
        d_water = x - shore
        z = 0.0
        z += max(0.0, (-x - 6)) * 0.055
        z += max(0.0, (x - 24)) * 0.06
        z += max(0.0, (y - 55)) * 0.03
        z += math.sin(x * 0.55) * math.cos(y * 0.4) * 0.07
        if 0 < d_water < river_width(y):
            # alveo basso e graduale: battigia senza scalini
            t = min(1.0, d_water / 3.2)
            z = z * (1 - t) + (-0.34 + math.sin(y * 0.3) * 0.04) * t
            far = river_width(y) - d_water
            if far < 2.6:
                z = z * (far / 2.6) + 0.05 * (1 - far / 2.6)
        if y < -13:
            z += (-13 - y) * 0.05
        grid[(i, j)] = len(terrain.verts)
        terrain.verts.append((x, y, z))
        terrain.uvs.append((x / 4.5, y / 4.5))
        if -2.4 < d_water <= 0:
            k = 1.0 - abs(d_water) / 2.4
            c = (1.0 - 0.30 * k, 1.0 - 0.28 * k, 0.98 - 0.26 * k)
        elif 0 < d_water < river_width(y):
            c = (0.78, 0.80, 0.74)
        elif x < -7 or x > 25:
            c = (0.49, 0.56, 0.35)
        else:
            c = (1.0, 1.0, 1.0)
        patch = 0.86 + 0.20 * (0.5 + 0.5 * math.sin(x * 0.16 + y * 0.11)) \
            * (0.5 + 0.5 * math.cos(y * 0.23 - x * 0.07))
        warm = 1.0 + 0.07 * math.sin(y * 0.31 + x * 0.13)
        s = patch * (0.94 + rng.random() * 0.10)
        terrain.colors.append((c[0] * s * warm, c[1] * s, c[2] * s / warm))
for j in range(NY - 1):
    for i in range(NX - 1):
        terrain.faces.append((grid[(i, j)], grid[(i + 1, j)],
                              grid[(i + 1, j + 1)], grid[(i, j + 1)]))
terrain_obj = terrain.build("Terrain_GravelBank", gravel_mat, smooth=True)
terrain_obj["role"] = "riva ghiaiosa e alveo; riceve ombre"

# Torrente
water = MeshBuilder()
rows = []
for k in range(29):
    y = -18 + k * 4.2
    shore = shoreline_x(y)
    row = []
    wdt = river_width(y)
    for x in (shore - 0.4, shore + wdt * 0.16, shore + wdt * 0.5,
              shore + wdt * 0.84, shore + wdt + 0.4):
        row.append(len(water.verts))
        water.verts.append((x, y, -0.10))
        water.uvs.append(((x - shore) / max(wdt, 1.0), y / 18.0))
        edge = min(1.0, min(x - shore, shore + wdt - x) / 2.4 + 0.18)
        water.colors.append((0.85, 1.0, 0.97, max(0.0, edge)))
    rows.append(row)
for a, b in zip(rows, rows[1:]):
    for i in range(4):
        water.faces.append((a[i], a[i + 1], b[i + 1], b[i]))
water_obj = water.build("River_Water", water_mat, smooth=True)
water_obj["role"] = "superficie torrente; shader flusso/riflessi da integrare in Three.js"
water_obj["flow_direction"] = "verso la camera (-Y locale, UV.y crescente a monte)"

# Alberi: tronchi + chiome alpha-card, separati per sponda
def add_tree(trunks, foliage, x, y, h, crown, trunk_r):
    sides = 6
    base_i = len(trunks.verts)
    for zz, rr in ((0.0, trunk_r), (h * 0.62, trunk_r * 0.45)):
        for s in range(sides):
            a = s / sides * math.tau
            trunks.verts.append((x + math.cos(a) * rr, y + math.sin(a) * rr, zz))
            trunks.uvs.append((s / sides, zz / h))
            trunks.colors.append(tint(light=0.85 + rng.random() * 0.3))
    for s in range(sides):
        n = (s + 1) % sides
        trunks.faces.append((base_i + s, base_i + n, base_i + sides + n, base_i + sides + s))
    for _b in range(3):
        bx, by = x + rng.uniform(-1, 1) * crown * 0.8, y + rng.uniform(-0.6, 0.6)
        bz = h * rng.uniform(0.55, 0.85)
        bi = len(trunks.verts)
        for zz, rr, ox, oy in ((h * 0.45, trunk_r * 0.5, 0, 0), (bz, trunk_r * 0.18, bx - x, by - y)):
            for s_ in range(5):
                a_ = s_ / 5 * math.tau
                trunks.verts.append((x + ox + math.cos(a_) * rr, y + oy + math.sin(a_) * rr, zz))
                trunks.uvs.append((s_ / 5, zz / h))
                trunks.colors.append(tint(light=0.8))
        for s_ in range(5):
            n_ = (s_ + 1) % 5
            trunks.faces.append((bi + s_, bi + n_, bi + 5 + n_, bi + 5 + s_))
    depth_tone = max(0.72, 1.08 - max(0.0, y) * 0.004)
    for k in range(9):
        f = rng.random()
        cz = h * (0.46 + 0.58 * f) + rng.uniform(-0.7, 0.7)
        spread = crown * rng.uniform(1.15, 2.35) * (1.08 - abs(f - 0.45) * 0.55)
        foliage.add_card(
            (x + rng.uniform(-0.55, 0.55) * crown,
             y + rng.uniform(-0.55, 0.55) * crown, cz),
            spread, spread * rng.uniform(0.95, 1.45),
            yaw=rng.uniform(-1.1, 1.1), tilt=rng.uniform(-0.28, 0.28),
            color=tint(light=depth_tone * rng.uniform(0.82, 1.12)))

left_trunks, left_foliage = MeshBuilder(), MeshBuilder()
for _ in range(46):
    y = rng.uniform(-9, 73)
    x = -6.4 - rng.random() * 11 - max(0.0, y - 30) * 0.05
    add_tree(left_trunks, left_foliage, x, y, rng.uniform(10, 17.5),
             rng.uniform(1.7, 3.2), rng.uniform(0.16, 0.34))
right_trunks, right_foliage = MeshBuilder(), MeshBuilder()
for _ in range(38):
    y = rng.uniform(4, 88)
    x = shoreline_x(y) + river_width(y) + 1.5 + rng.random() * 8
    add_tree(right_trunks, right_foliage, x, y, rng.uniform(6.5, 13.5),
             rng.uniform(1.6, 3.0), rng.uniform(0.14, 0.28))
back_trunks, back_foliage = MeshBuilder(), MeshBuilder()
for _ in range(30):
    y = rng.uniform(68, 98)
    x = rng.uniform(-26, 36)
    if shoreline_x(y) < x < shoreline_x(y) + river_width(y) + 1:
        continue
    add_tree(back_trunks, back_foliage, x, y, rng.uniform(8, 14),
             rng.uniform(2.0, 3.8), 0.2)

for name, builder, mat, role in [
    ("Trees_LeftBank_Trunks", left_trunks, trunk_mat, "tronchi parete alberata sinistra"),
    ("Trees_LeftBank_Foliage", left_foliage, foliage_mat, "chiome alpha-card sinistra; vento in runtime"),
    ("Trees_RightBank_Trunks", right_trunks, trunk_mat, "tronchi sponda destra"),
    ("Trees_RightBank_Foliage", right_foliage, foliage_mat, "chiome alpha-card destra"),
    ("Trees_Background_Trunks", back_trunks, trunk_mat, "tronchi fondo bosco"),
    ("Trees_Background_Foliage", back_foliage, foliage_mat, "chiome fondo bosco"),
]:
    obj = builder.build(name, mat)
    obj["role"] = role

# Cespugli
bushes = MeshBuilder()
for _ in range(150):
    y = rng.uniform(-12, 74)
    x = -2.6 - rng.random() * 4.5 if rng.random() < 0.62 else shoreline_x(y) + river_width(y) + 0.4 + rng.random() * 3.5
    s = rng.uniform(0.9, 2.6)
    bushes.add_card((x, y, s * 0.42), s * 1.7, s * 1.25,
                    yaw=rng.uniform(-0.8, 0.8), color=tint(light=0.9))
for _ in range(210):
    y = rng.uniform(-14, 62)
    if rng.random() < 0.68:
        x = rng.uniform(-9.5, -3.4)
    else:
        x = shoreline_x(y) + river_width(y) + rng.uniform(0.2, 3.2)
    sc = rng.uniform(1.5, 3.4)
    bushes.add_card((x, y, sc * 0.42), sc * 1.5, sc * 1.05,
                    yaw=rng.uniform(-0.9, 0.9),
                    color=tint(light=rng.uniform(0.72, 1.0)))
bushes_obj = bushes.build("Bushes_Riverbank", foliage_mat)
bushes_obj["role"] = "cespugli ai margini della riva"

# Erba
grass = MeshBuilder()
for _ in range(240):
    y = rng.uniform(-14, 56) if rng.random() < 0.7 else rng.choice(
        [rng.uniform(-8, 2), rng.uniform(8, 22), rng.uniform(28, 48)])
    shore = shoreline_x(y)
    zone = rng.random()
    if zone < 0.45:
        x = rng.uniform(shore - 2.2, shore - 0.5)      # margine battigia
    elif zone < 0.8:
        x = rng.uniform(-16, -8.5)                     # piede parete alberata
    else:
        x = shore + river_width(y) + rng.uniform(0.4, 2.4)  # sponda opposta
    s = rng.uniform(0.45, 1.0)
    grass.add_card((x, y, 0.28 * s), 0.85 * s, 0.62 * s,
                   yaw=rng.uniform(-0.9, 0.9), color=tint())
grass_obj = grass.build("Grass_Tufts", grass_mat)
grass_obj["role"] = "ciuffi d'erba alpha-card sulla ghiaia e ai margini"

# Ciottoli / rocce primo piano (ottaedri schiacciati)
rocks = MeshBuilder()
for _ in range(300):
    y = rng.uniform(-15, 58)
    shore = shoreline_x(y)
    x = rng.uniform(shore - 13, shore - 0.4) if rng.random() < 0.85 else rng.uniform(shore + 0.3, shore + 2.2)
    s_ = 0.08 + (rng.random() ** 2) * 0.36
    cz = 0.02 + s_ * 0.32
    c = tint(light=rng.uniform(0.6, 0.95))
    # icosfera schiacciata: ciottolo arrotondato naturale
    phi = (1 + 5 ** 0.5) / 2
    verts = [(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
             (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
             (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
             (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
             (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
             (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    base_i = len(rocks.verts)
    yaw = rng.uniform(0, math.tau)
    for vx, vy, vz in verts:
        n = math.sqrt(vx * vx + vy * vy + vz * vz)
        lx, ly, lz = vx / n * s_ * 1.25, vy / n * s_, vz / n * s_ * 0.55
        rx = lx * math.cos(yaw) - ly * math.sin(yaw)
        ry = lx * math.sin(yaw) + ly * math.cos(yaw)
        rocks.verts.append((x + rx, y + ry, cz + lz))
        rocks.uvs.append((0.5, 0.5))
        rocks.colors.append(c)
    for f in faces:
        rocks.faces.append(tuple(base_i + i for i in f))
rocks_obj = rocks.build("Rocks_Pebbles", rock_mat, smooth=True)
rocks_obj["role"] = "ciottoli e rocce in primo piano; istanziabili in runtime"

# Colline lontane: dorsale morbida unica (D-08), picchi fuori asse
hills = MeshBuilder()
for layer_y, layer_h, tone in ((118, 10.5, 0.82), (142, 15.0, 0.95)):
    top, base = [], []
    for i in range(41):
        x = -110 + i * 5.5
        h = layer_h * (0.45
                       + 0.38 * math.exp(-((x + 52) / 34) ** 2)
                       + 0.30 * math.exp(-((x - 58) / 40) ** 2)
                       + 0.16 * math.exp(-((x - 4) / 22) ** 2)
                       + 0.05 * math.sin(x * 0.11))
        top.append(len(hills.verts))
        hills.verts.append((x, layer_y + abs(x) * 0.06, h))
        hills.uvs.append((i / 40, 1)); hills.colors.append((tone, tone * 1.08, tone))
        base.append(len(hills.verts))
        hills.verts.append((x, layer_y - 14, -2.0))
        hills.uvs.append((i / 40, 0)); hills.colors.append((tone * 0.8, tone * 0.9, tone * 0.8))
    for i in range(40):
        hills.faces.append((base[i], base[i + 1], top[i + 1], top[i]))
hills_obj = hills.build("Hills_Distant", hill_mat, smooth=True)
hills_obj["role"] = "dorsale collinare morbida di fondo, nebbia atmosferica in runtime"

# Cupola cielo con gradiente (ampio cielo per Sole/Luna artistici)
sky_builder = MeshBuilder()
SEG, RINGS, R = 28, 12, 190
for j in range(RINGS + 1):
    phi = -0.06 + (math.pi / 2 + 0.06) * j / RINGS
    for i in range(SEG):
        th = i / SEG * math.tau
        x = math.cos(phi) * math.sin(th) * R
        y = math.cos(phi) * math.cos(th) * R
        z = math.sin(phi) * R
        sky_builder.verts.append((x, y, z))
        sky_builder.uvs.append((i / SEG, j / RINGS))
        t = max(0.0, math.sin(phi)) ** 0.58
        horizon = (0.69, 0.77, 0.85)
        top = (0.37, 0.62, 0.88)
        sky_builder.colors.append(tuple(horizon[k] + (top[k] - horizon[k]) * t for k in range(3)))
for j in range(RINGS):
    for i in range(SEG):
        a = j * SEG + i
        b = j * SEG + (i + 1) % SEG
        sky_builder.faces.append((b, a, a + SEG, b + SEG))  # normali verso interno
sky_mat = bpy.data.materials.new("Mat_SkyDome")
sky_mat.use_nodes = True
nodes = sky_mat.node_tree.nodes
nodes.clear()
out = nodes.new("ShaderNodeOutputMaterial")
emit = nodes.new("ShaderNodeEmission")
emit.name = "SkyEmission"
vc = nodes.new("ShaderNodeVertexColor")
vc.layer_name = "Col"
sky_mat.node_tree.links.new(vc.outputs["Color"], emit.inputs["Color"])
sky_mat.node_tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])
sky_obj = sky_builder.build("Sky_Dome", sky_mat, smooth=True)
sky_obj["role"] = "cupola cielo gradiente; shader atmosfera in runtime"

# Dischi Sole/Luna segnaposto (posizione artistica, sempre visibili)
def disc(name, center, radius, color, strength, role):
    bpy.ops.mesh.primitive_circle_add(vertices=40, radius=radius, fill_type='NGON',
                                      location=center)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = Euler((math.radians(90 - 12), 0, 0))
    mat = principled("Mat_" + name, color, emission=color, emission_strength=strength)
    obj.data.materials.append(mat)
    obj["role"] = role
    obj["display_only"] = True
    return obj

sun_disc = disc("Sun_Disc_Display", (-6, 112, 56), 4.0, (1.0, 0.94, 0.78), 2.4,
                "disco Sole: posizione artistica da adattatore, NON usare per la luce")
moon_disc = disc("Moon_Disc_Display", (26, 112, 46), 3.3, (0.88, 0.92, 0.98), 0.55,
                 "disco Luna: fase/orientamento reali, posizione artistica da adattatore")

# Camera portrait fissa
cam_data = bpy.data.cameras.new("Camera_Portrait")
cam_data.sensor_fit = 'VERTICAL'
cam_data.angle_y = math.radians(VERTICAL_FOV_DEG)
cam_data.clip_start = 0.1
cam_data.clip_end = 600
camera = bpy.data.objects.new("Camera_Portrait", cam_data)
bpy.context.collection.objects.link(camera)
camera.location = (0, -15.5, 2.35)
camera.rotation_euler = Euler((math.radians(90 + CAMERA_PITCH_DEG), 0, 0))
camera["azimuth_deg"] = CAMERA_AZIMUTH_DEG
camera["azimuth_uncertainty_deg"] = 11.25
camera["pitch_deg"] = CAMERA_PITCH_DEG
camera["pitch_status"] = "ipotesi da calibrare, non definitiva"
camera["vertical_fov_deg"] = VERTICAL_FOV_DEG
camera["aspect"] = "9:16"
scene.camera = camera

# Luci reali: preset giorno (f1) / tramonto (f100) / notte (f200)
def sun_light(name, energy, color):
    data = bpy.data.lights.new(name, type='SUN')
    data.energy = energy
    data.color = color
    data.angle = math.radians(1.2)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return obj

sun = sun_light("Sun_Light_Real", 4.2, (1.0, 0.96, 0.88))
sun["role"] = "luce solare da posizione astronomica reale (adattatore)"
moon = sun_light("Moon_Light_Real", 0.0, (0.62, 0.72, 0.95))
moon["role"] = "luce lunare debole da posizione reale; niente ombre in v1"

world = bpy.data.worlds.new("World_Finestra")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.62, 0.74, 0.88, 1)
bg.inputs["Strength"].default_value = 0.55
scene.world = world


def aim_light(obj, from_direction):
    """Orienta la luce: i raggi viaggiano da from_direction verso la scena."""
    direction = Vector(from_direction).normalized()
    obj.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()


# Direzioni reali approssimate del 13 dicembre (calibrazione Nure)
PRESETS = [
    # frame, sun_dir, sun_energy, sun_color, moon_dir, moon_energy, world_color, world_strength, sky_strength
    (1,   (-0.36, 0.86, 0.37), 4.2, (1.0, 0.96, 0.88), (-0.9, 0.3, 0.17), 0.0,  (0.62, 0.74, 0.88), 0.55, 1.0),
    (100, (0.56, 0.83, 0.02),  1.5, (1.0, 0.52, 0.26), (-0.16, 0.91, 0.42), 0.05, (0.55, 0.42, 0.42), 0.34, 0.55),
    (200, (0.4, -0.5, -0.75),  0.0, (1.0, 0.6, 0.4),   (0.35, 0.88, 0.32), 0.22, (0.05, 0.09, 0.17), 0.16, 0.10),
]
for frame, sdir, senergy, scolor, mdir, menergy, wcolor, wstr, skystr in PRESETS:
    scene.frame_set(frame)
    aim_light(sun, sdir)
    sun.data.energy = senergy
    sun.data.color = scolor
    sun.keyframe_insert("rotation_euler", frame=frame)
    sun.data.keyframe_insert("energy", frame=frame)
    sun.data.keyframe_insert("color", frame=frame)
    aim_light(moon, mdir)
    moon.data.energy = menergy
    moon.keyframe_insert("rotation_euler", frame=frame)
    moon.data.keyframe_insert("energy", frame=frame)
    bg.inputs["Color"].default_value = (*wcolor, 1)
    bg.inputs["Strength"].default_value = wstr
    bg.inputs["Color"].keyframe_insert("default_value", frame=frame)
    bg.inputs["Strength"].keyframe_insert("default_value", frame=frame)
    emit.inputs["Strength"].default_value = skystr
    emit.inputs["Strength"].keyframe_insert("default_value", frame=frame)
    for _disc, _strength in ((sun_disc, {1: 2.4, 100: 1.3, 200: 0.10}[frame]),
                             (moon_disc, {1: 0.30, 100: 0.75, 200: 1.6}[frame])):
        _bsdf = next(n for n in _disc.data.materials[0].node_tree.nodes
                     if n.type == 'BSDF_PRINCIPLED')
        _bsdf.inputs["Emission Strength"].default_value = _strength
        _bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)
scene.frame_start, scene.frame_end = 1, 200
scene.frame_set(1)

# Render portrait
scene.render.engine = 'CYCLES'
scene.cycles.samples = 14
scene.cycles.use_denoising = True
scene.cycles.device = 'CPU'
scene.render.resolution_x = 720
scene.render.resolution_y = 1520  # 9:19 portrait smartphone
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'

# Salvataggio + export
blend_path = ROOT / "blender" / "scenes" / "finestra_nure_blockout_v31.blend"
blend_path.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

glb_path = ROOT / "assets" / "models" / "finestra_nure_blockout_v31.glb"
gltf_path = ROOT / "assets" / "models" / "finestra_nure_blockout_v31.gltf"
glb_path.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=str(glb_path), export_format='GLB',
    export_cameras=True, export_lights=False, export_apply=True,
    export_animations=False,
    export_yup=True, export_extras=True)
# glTF embedded (JSON testuale con data URI) per canali che non trasportano
# binari: export separato + incorporamento buffer/texture.
import base64 as _b64
_sep_dir = glb_path.parent / "_separate"
_sep_dir.mkdir(exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=str(_sep_dir / "finestra_nure_blockout_v31.gltf"), export_format='GLTF_SEPARATE',
    export_cameras=True, export_lights=False, export_apply=True,
    export_animations=False,
    export_yup=True, export_extras=True)
_doc = json.loads((_sep_dir / "finestra_nure_blockout_v31.gltf").read_text(encoding="utf-8"))
for _buf in _doc.get("buffers", []):
    _uri = _buf.get("uri", "")
    if _uri and not _uri.startswith("data:"):
        _data = (_sep_dir / _uri).read_bytes()
        _buf["uri"] = "data:application/octet-stream;base64," + _b64.b64encode(_data).decode()
for _img in _doc.get("images", []):
    _uri = _img.get("uri", "")
    if _uri and not _uri.startswith("data:"):
        _data = (_sep_dir / _uri).read_bytes()
        _mime = "image/png" if _uri.lower().endswith(".png") else "image/jpeg"
        _img["uri"] = f"data:{_mime};base64," + _b64.b64encode(_data).decode()
        _img["mimeType"] = _mime
gltf_path.write_text(json.dumps(_doc), encoding="utf-8")

stats = {"objects": [], "total_triangles": 0}
for obj in scene.objects:
    entry = {"name": obj.name, "type": obj.type,
             "role": obj.get("role", ""), "location": [round(v, 3) for v in obj.location]}
    if obj.type == 'MESH':
        tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
        entry["vertices"] = len(obj.data.vertices)
        entry["triangles"] = tris
        entry["materials"] = [m.name if m else None for m in obj.data.materials]
        stats["total_triangles"] += tris
    stats["objects"].append(entry)
stats["blend_bytes"] = blend_path.stat().st_size
stats["glb_bytes"] = glb_path.stat().st_size
stats["gltf_embedded_bytes"] = gltf_path.stat().st_size
(ROOT / "docs" / "scene_stats_v31.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
print("BLOCKOUT_STATS", json.dumps({k: stats[k] for k in
      ("total_triangles", "blend_bytes", "glb_bytes", "gltf_embedded_bytes")}))

if RENDER:
    renders = ROOT / "renders"
    renders.mkdir(parents=True, exist_ok=True)
    for frame, name in [(1, "render_giorno_v31.png"), (100, "render_tramonto_v31.png"),
                        (200, "render_notte_v31.png")]:
        scene.frame_set(frame)
        scene.render.filepath = str(renders / name)
        bpy.ops.render.render(write_still=True)
        print("RENDER_OK", name)
print("BLOCKOUT_DONE")
