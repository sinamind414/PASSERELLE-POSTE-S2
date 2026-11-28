# -*- coding: utf-8 -*-
"""
MAQUETTE BIM — Passerelle piétonne démontable, Poste S2, Arzew (Sonatrach)
Générateur Blender 5.0 (bpy) — site complet + réseaux + cotation/annotations.

Usage :
    blender --background --python maquette_passerelle_s2.py

Sorties :
    - maquette_passerelle_s2.blend
    - renders/maquette_vue_3-4.png
    - renders/maquette_plan.png

Système de coordonnées : X,Y = plan DXF (mètres) ; Z = altitude (m) ; Z up.
"""

import bpy
import math
import os
from mathutils import Vector

# ---------------------------------------------------------------------------
# 0. CHEMINS
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
RENDER_DIR = os.path.join(BASE_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. RÉINITIALISATION SCÈNE + UNITÉS
# ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'

# Collection principale
main_col = bpy.data.collections.new("PASSERELLE_S2")
scene.collection.children.link(main_col)


def link_to_main(ob):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    main_col.objects.link(ob)


# ---------------------------------------------------------------------------
# 2. MATÉRIAUX
# ---------------------------------------------------------------------------
def mat(name, rgba, metallic=0.0, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    return m


M = {
    "beton":     mat("Béton",              (0.62, 0.62, 0.60, 1), 0.0, 0.85),
    "acier":     mat("Acier galvanisé",    (0.55, 0.58, 0.62, 1), 0.85, 0.35),
    "tablier":   mat("Tablier / platelage",(0.30, 0.33, 0.38, 1), 0.6, 0.5),
    "sol":       mat("Sol / terrain",      (0.55, 0.50, 0.40, 1), 0.0, 0.95),
    "plateau":   mat("Plateau NE",         (0.58, 0.53, 0.43, 1), 0.0, 0.95),
    "route":     mat("Chaussée 2x2",       (0.16, 0.16, 0.17, 1), 0.0, 0.9),
    "marquage":  mat("Marquage",           (0.85, 0.85, 0.80, 1), 0.0, 0.7),
    "ballast":   mat("Ballast voie ferrée",(0.35, 0.33, 0.30, 1), 0.0, 1.0),
    "rail":      mat("Rail acier",         (0.45, 0.45, 0.48, 1), 0.9, 0.3),
    "gaz":       mat("Réseau Gaz RGG3",    (0.95, 0.75, 0.10, 1), 0.3, 0.4),
    "hta":       mat("Réseau HTA 30kV",    (0.90, 0.35, 0.05, 1), 0.3, 0.4),
    "hydro":     mat("Conduite 42\" Brut", (0.75, 0.05, 0.05, 1), 0.4, 0.35),
    "eau":       mat("Réseau Eau UDE",     (0.05, 0.35, 0.85, 1), 0.3, 0.4),
    "fibre":     mat("Fibre optique",      (0.85, 0.10, 0.75, 1), 0.1, 0.5),
    "texte":     mat("Annotations",        (0.02, 0.02, 0.02, 1), 0.0, 0.9),
    "grue":      mat("Zone grutage",       (0.95, 0.55, 0.10, 1), 0.0, 0.8),
}


# ---------------------------------------------------------------------------
# 3. GÉOMÉTRIE — helpers
# ---------------------------------------------------------------------------
def add_box(name, center, size, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    ob.data.materials.append(material)
    link_to_main(ob)
    return ob


def add_beam(name, a, b, width, height, material):
    """Poutre rectangulaire reliant deux points 3D (X local = longueur)."""
    a = Vector(a); b = Vector(b)
    d = b - a
    L = d.length
    if L < 1e-6:
        return None
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.object
    ob.name = name
    ob.scale = (L, width, height)
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('X', 'Z')
    ob.location = (a + b) / 2.0
    ob.data.materials.append(material)
    link_to_main(ob)
    return ob


def add_pipe(name, pts, radius, material):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    ob = bpy.data.objects.new(name, cu)
    main_col.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def add_label(text, loc, size=2.2, material=None, rot=(0, 0, 0)):
    bpy.ops.object.text_add(location=loc)
    ob = bpy.context.object
    ob.name = "LBL_" + text[:18]
    ob.data.body = text
    ob.data.size = size
    ob.data.align_x = 'CENTER'
    ob.data.align_y = 'CENTER'
    ob.rotation_euler = rot
    ob.data.materials.append(material or M["texte"])
    link_to_main(ob)
    return ob


# ---------------------------------------------------------------------------
# 4. DONNÉES DU PROJET (axes d'appuis, DXF)
# ---------------------------------------------------------------------------
# Poteaux principaux P1-P6 : (nom, X, Y, Z terrain)
MAIN = [
    ("P1", 81.50, 27.14, 27.30),
    ("P2", 81.50, 36.24, 25.10),
    ("P3", 81.50, 48.30, 23.00),
    ("P4", 81.50, 60.77, 22.40),
    ("P5", 81.50, 74.73, 22.65),
    ("P6", 81.50, 84.94, 22.75),
]
# Rampe en U côté NE P7-P15 : (nom, X, Y)
RAMP = [
    ("P7",  86.63,  89.90),
    ("P8", 100.61,  89.52),
    ("P9", 112.61,  89.22),
    ("P10",124.60,  88.93),
    ("P11",136.59,  88.50),
    ("P12",143.39,  93.10),
    ("P13",138.70,  98.60),
    ("P14",129.02,  99.28),
    ("P15",117.32, 100.28),
]

Z_DECK_MAIN = 33.60          # tablier haut (franchissement 2x2 + voie ferrée)
Z_PLATEAU   = 28.00          # plateau NE (arrivée de la rampe)
Z_RAMP_END  = 28.10          # radier bas de la rampe (dénivelé ~5,5 m)
DECK_W      = 3.00           # largeur tablier
DECK_T      = 0.35           # épaisseur tablier
COL         = 0.75           # section poteau béton 0,75 x 0,75
FOOT        = 3.00           # semelle isolée 3,00 x 3,00
FOOT_H      = 0.60
RAIL_H      = 1.10           # garde-corps


# ---------------------------------------------------------------------------
# 5. SOL, PLATEAU NE, 2x2 VOIES, VOIE FERRÉE
# ---------------------------------------------------------------------------
add_box("Sol_general", (110, 62, 21.0), (170, 150, 2.0), M["sol"])
# Plateau NE (arrivée rampe) — de Z=22 à Z=28
add_box("Plateau_NE", (118, 92, 25.0), (78, 34, 6.0), M["plateau"])

# 2x2 voies — axe X, largeur ~18 m, à Y≈67
add_box("Chaussee_2x2", (110, 67.0, 22.35), (120, 18.0, 0.30), M["route"])
for i, yy in enumerate([62.5, 66.0, 68.0, 71.5]):
    add_box("Marquage_%d" % i, (110, yy, 22.52), (120, 0.15, 0.02), M["marquage"])

# Voie ferrée — axe X, à Y≈48
add_box("Ballast_voie_ferree", (110, 48.0, 22.55), (130, 5.0, 0.50), M["ballast"])
for dy in (-0.72, 0.72):
    add_box("Rail_%s" % ("N" if dy > 0 else "S"),
            (110, 48.0 + dy, 22.95), (130, 0.10, 0.16), M["rail"])

# 42" hydrocarbures — coupe le franchissement au sud (Y≈31)
add_pipe("Reseau_42_Brut", [(52, 31.0, 22.6), (165, 31.0, 22.6)], 0.53, M["hydro"])

# Réseaux le long de la rampe (branche Sud / Nord) au niveau plateau
add_pipe("Reseau_Gaz_RGG3", [(84, 90.0, 28.3), (139, 88.4, 28.3)], 0.20, M["gaz"])
add_pipe("Reseau_HTA_30kV", [(108, 101.0, 28.3), (146, 92.0, 28.3)], 0.16, M["hta"])
add_pipe("Reseau_Eau_UDE",  [(139, 95.5, 28.3), (147, 90.5, 28.3)], 0.18, M["eau"])
add_pipe("Reseau_Fibre",    [(112, 86.0, 28.3), (140, 86.0, 28.3)], 0.08, M["fibre"])

# Zones de grutage (repères au sol) — G3 sur la 2x2
for i, (gx, gy) in enumerate([(70, 67), (95, 67), (120, 67)]):
    add_box("Zone_grutage_G%d" % (i + 1), (gx, gy, 22.60), (10, 10, 0.05), M["grue"])
add_label("G3 (sur 2x2)", (120, 67, 23.0), 1.8, M["texte"])


# ---------------------------------------------------------------------------
# 6. PASSERELLE — poteaux, semelles, tablier, garde-corps
# ---------------------------------------------------------------------------
def build_pier(nom, x, y, z_ground, z_deck, foot=True):
    if foot:
        add_box("Semelle_" + nom, (x, y, z_ground + FOOT_H / 2),
                (FOOT, FOOT, FOOT_H), M["beton"])
    z0 = z_ground + (FOOT_H if foot else 0.0)
    add_beam("Poteau_" + nom, (x, y, z0), (x, y, z_deck - DECK_T),
             COL, COL, M["beton"])


def railing_segment(nom, a, b, z_a, z_b):
    """Garde-corps des deux côtés d'un segment (a,b en plan)."""
    a = Vector((a[0], a[1])); b = Vector((b[0], b[1]))
    d = b - a
    L = d.length
    if L < 1e-6:
        return
    n = d.normalized()
    perp = Vector((-n.y, n.x)) * (DECK_W / 2.0 - 0.05)
    for side, s in (("L", 1), ("R", -1)):
        off = perp * s
        pa = (a.x + off.x, a.y + off.y, z_a + RAIL_H)
        pb = (b.x + off.x, b.y + off.y, z_b + RAIL_H)
        add_beam("MR_%s_%s" % (nom, side), pa, pb, 0.06, 0.06, M["acier"])
        # poteaux de garde-corps tous les ~2.5 m
        nb = max(1, int(L // 2.5))
        for k in range(nb + 1):
            t = k / nb
            px = a.x + off.x + (b.x - a.x) * t
            py = a.y + off.y + (b.y - a.y) * t
            pz = z_a + (z_b - z_a) * t
            add_beam("MRP_%s_%s_%d" % (nom, side, k),
                     (px, py, pz), (px, py, pz + RAIL_H), 0.05, 0.05, M["acier"])


# --- Tablier principal P1->P6 (niveau Z_DECK_MAIN) ---
main_pts = [(x, y, Z_DECK_MAIN) for (_, x, y, _) in MAIN]
for i in range(len(MAIN) - 1):
    n0, x0, y0, zg0 = MAIN[i]
    n1, x1, y1, zg1 = MAIN[i + 1]
    add_beam("Tablier_%s_%s" % (n0, n1),
             (x0, y0, Z_DECK_MAIN), (x1, y1, Z_DECK_MAIN),
             DECK_W, DECK_T, M["tablier"])
    railing_segment("%s_%s" % (n0, n1), (x0, y0), (x1, y1), Z_DECK_MAIN, Z_DECK_MAIN)
    build_pier(n0, x0, y0, zg0, Z_DECK_MAIN)
build_pier(MAIN[-1][0], MAIN[-1][1], MAIN[-1][2], MAIN[-1][3], Z_DECK_MAIN)

# --- Rampe en U P6->P7->...->P15 (descente Z_DECK_MAIN -> Z_RAMP_END) ---
ramp_pts = [(x, y) for (_, x, y) in RAMP]
# séquence complète : P6 puis P7..P15
seq = [(MAIN[-1][1], MAIN[-1][2], Z_DECK_MAIN, MAIN[-1][0])] + \
      [(x, y, None, nom) for (nom, x, y) in RAMP]

# altitudes de la rampe : linéaire de Z_DECK_MAIN (P7) à Z_RAMP_END (P15)
n_seg = len(RAMP)  # P7..P15
ramp_z = {}
for i, (nom, x, y) in enumerate(RAMP):
    t = i / (n_seg - 1)
    ramp_z[nom] = Z_DECK_MAIN + (Z_RAMP_END - Z_DECK_MAIN) * t

# tablier rampe (P6->P7 puis P7->P8 ... P14->P15)
ramp_chain = [("P6", MAIN[-1][1], MAIN[-1][2], Z_DECK_MAIN)] + \
             [(nom, x, y, ramp_z[nom]) for (nom, x, y) in RAMP]
for i in range(len(ramp_chain) - 1):
    n0, x0, y0, z0 = ramp_chain[i]
    n1, x1, y1, z1 = ramp_chain[i + 1]
    add_beam("Tablier_%s_%s" % (n0, n1), (x0, y0, z0), (x1, y1, z1),
             DECK_W, DECK_T, M["tablier"])
    railing_segment("%s_%s" % (n0, n1), (x0, y0), (x1, y1), z0, z1)

# poteaux + semelles de la rampe (sur plateau Z_PLATEAU)
for (nom, x, y) in RAMP:
    build_pier(nom, x, y, Z_PLATEAU, ramp_z[nom])

# Escalier / palier de descente en bout de rampe (P15 -> sol)
p15 = RAMP[-1]
add_beam("Palier_bas", (p15[1], p15[2], Z_RAMP_END),
         (p15[1] - 6, p15[2] - 6, Z_PLATEAU - 1.0), DECK_W, DECK_T, M["tablier"])


# ---------------------------------------------------------------------------
# 7. ANNOTATIONS / COTATION
# ---------------------------------------------------------------------------
# Repères d'axes P1..P15 (marqueur vertical + étiquette)
for (nom, x, y, zg) in MAIN:
    add_beam("Repere_" + nom, (x, y, zg), (x, y, Z_DECK_MAIN + 2.5), 0.06, 0.06, M["texte"])
    add_label(nom, (x, y - 2.2, Z_DECK_MAIN + 3.2), 2.4, M["texte"])
for (nom, x, y) in RAMP:
    z = ramp_z[nom]
    add_beam("Repere_" + nom, (x, y, Z_PLATEAU), (x, y, z + 2.5), 0.06, 0.06, M["texte"])
    add_label(nom, (x, y + 2.2, z + 3.2), 2.4, M["texte"])

# Niveaux clés
add_label("Tablier +33,60", (81.5, 55, Z_DECK_MAIN + 5.0), 2.6, M["texte"])
add_label("Plateau NE +28,00", (120, 96, Z_PLATEAU + 3.0), 2.4, M["texte"])
add_label("Sol 2x2 +22,40", (110, 74, 23.5), 2.2, M["texte"])

# Étiquettes réseaux
add_label("42\" Brut", (70, 31, 24.0), 2.6, M["hydro"])
add_label("Gaz RGG3", (100, 90, 30.0), 2.2, M["gaz"])
add_label("HTA 30 kV", (132, 99, 30.0), 2.2, M["hta"])
add_label("Eau UDE", (145, 94, 30.0), 2.0, M["eau"])
add_label("Fibre", (124, 86, 29.8), 1.8, M["fibre"])

# Cotation de la travée principale (38,77 m) — ligne + texte
add_beam("Cote_travee", (81.5, 48.30, Z_DECK_MAIN + 6.5),
         (81.5, 84.94, Z_DECK_MAIN + 6.5), 0.05, 0.05, M["texte"])
add_label("Travée ~38,77 m", (81.5, 66, Z_DECK_MAIN + 8.0), 2.4, M["texte"])

# Titre
add_label("PASSERELLE S2 — ARZEW", (110, 20, 30.0), 4.0, M["texte"])


# ---------------------------------------------------------------------------
# 8. ÉCLAIRAGE + MONDE
# ---------------------------------------------------------------------------
world = bpy.data.worlds.new("Monde")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.55, 0.68, 0.85, 1.0)   # ciel
bg.inputs[1].default_value = 1.0

bpy.ops.object.light_add(type='SUN', location=(60, -40, 120))
sun = bpy.context.object
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(50), 0, math.radians(35))

# Lumière de remplissage (area) pour un rendu plus doux/professionnel
bpy.ops.object.light_add(type='AREA', location=(180, 140, 90))
fill = bpy.context.object
fill.data.energy = 150000
fill.data.size = 100
fill.rotation_euler = (math.radians(55), 0, math.radians(210))


# ---------------------------------------------------------------------------
# 9. CAMÉRAS + RENDUS
# ---------------------------------------------------------------------------
def make_camera(name, loc, look_at, ortho=False, ortho_scale=180):
    cam_data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    cam.location = loc
    direction = Vector(look_at) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = ortho_scale
    return cam


# Rendu 3/4 (perspective aérienne)
cam_34 = make_camera("Cam_3-4", (215, -35, 125), (108, 66, 20), ortho=False)
cam_34.data.lens = 50
scene.camera = cam_34

# Rendu plan (orthographique, vue de dessus)
cam_plan = make_camera("Cam_Plan", (110, 62, 200), (110, 62, 0), ortho=True, ortho_scale=170)

# Rendu gros plan rampe en U (P7->P15 + demi-tour 180)
cam_ramp = make_camera("Cam_Rampe", (188, 42, 82), (116, 92, 30), ortho=False)
cam_ramp.data.lens = 42

# Moteur : Cycles CPU (fiable en --background)
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.view_settings.view_transform = 'Standard'

# Rendu vue 3/4
scene.camera = cam_34
scene.render.filepath = os.path.join(RENDER_DIR, "maquette_vue_3-4.png")
bpy.ops.render.render(write_still=True)

# Rendu plan
scene.camera = cam_plan
scene.render.filepath = os.path.join(RENDER_DIR, "maquette_plan.png")
bpy.ops.render.render(write_still=True)

# Rendu gros plan rampe
scene.camera = cam_ramp
scene.render.filepath = os.path.join(RENDER_DIR, "maquette_rampe.png")
bpy.ops.render.render(write_still=True)

# Caméra par défaut à la sauvegarde
scene.camera = cam_34

# ---------------------------------------------------------------------------
# 9bis. CENTRAGE DU MODÈLE SUR L'ORIGINE
# (pour que la vue 3D s'ouvre directement sur la maquette, sans "Home")
# ---------------------------------------------------------------------------
CENTER = Vector((110.0, 62.0, 25.0))
for ob in scene.objects:
    ob.location -= CENTER

# ---------------------------------------------------------------------------
# 10. SAUVEGARDE .blend
# ---------------------------------------------------------------------------
blend_path = os.path.join(BASE_DIR, "maquette_passerelle_s2.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

print("=" * 60)
print("MAQUETTE GÉNÉRÉE")
print("  .blend :", blend_path)
print("  rendu  :", os.path.join(RENDER_DIR, "maquette_vue_3-4.png"))
print("  plan   :", os.path.join(RENDER_DIR, "maquette_plan.png"))
print("  rampe  :", os.path.join(RENDER_DIR, "maquette_rampe.png"))
print("=" * 60)