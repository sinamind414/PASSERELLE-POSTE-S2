# ==============================================================================
# SCRIPT BLENDER 3D — RELIEF RÉEL MNT (GRILLE 2,5 m) — POSTE DE CONTRÔLE S2
# SONATRACH — Activité Liquéfaction & Séparation / DRI Arzew (ZIA)
# ==============================================================================
# ÉTAT DES LIEUX PUR (TERRAIN SEUL — AUCUN PROJET DE PASSERELLE SUR CETTE SCÈNE)
# Source : Levé topographique réel DXF (1 036 points 3D, grille MNT 2,5 m,
#          175 x 97 = 16 975 sommets, RMS = 0.15 m) + calage repères PT-01 à PT-12.
# Compatibilité : Blender 3.6, 4.0, 4.2, 4.3 et 5.0+ (aucune librairie externe).
#
# MODE D'EMPLOI DANS BLENDER :
#   1. Ouvrir Blender (scène vide OU votre fichier maquette_S2_fusionnee.blend).
#   2. Aller dans l'onglet "Scripting" -> "Open" -> ouvrir ce fichier .py.
#   3. Cliquer sur "Run Script" (▶) ou appuyer sur Alt + P.
#   4. Option Google Earth : si vous placez l'image "TERRAIN_SEUL_GE_reglé.jpg"
#      dans le même dossier que votre .blend et mettez USE_ORTHOPHOTO = True,
#      le script crée aussi un shader prêt à draper la photo satellite sur le MNT.
#
# COLLECTIONS CRÉÉES :
#   - 01_MNT_Relief_Reel_2m5       : Surface MNT réelle (grille 2,5 m) + courbes 1 m / 5 m
#   - 02_Voiries_et_Rail_Reels     : 24 tronçons voirie réelle + Artère S2 (1%->4.3%->7.3%) + Rail CHF
#   - 03_Bati_Existant_S2_et_Stade : Poste S2 sur socle (+1,51 m), Stade SONATRACH (100x60 m), 62 arbres
#   - 04_Reperes_Topographiques_PT : Balises 3D PT-01, PT-05, PT-09, PT-12, Giratoire, PK+40, Delta 7,50 m
#   - 05_Eclairage_et_Cameras      : Soleil Arzew + 3 caméras (Vue Google Earth, Plan, Profil Delta)
# ==============================================================================

import bpy
import bmesh
import math
import os
import zlib
import base64
import json
import struct
from mathutils import Vector, Matrix

# ------------------------------------------------------------------------------
# PARAMÈTRES UTILISATEUR
# ------------------------------------------------------------------------------
CLEAR_SCENE    = True     # Mettre False pour injecter le relief dans un .blend existant !
Z_OFFSET       = -22.0    # -22.0 m = même origine Z que maquette_S2_fusionnee.blend (0.0 = altitudes NGA réelles)
EXAGGERATION_Z = 1.0      # 1.0 = relief réel strict (échelle 1:1) ; mettre 1.5 ou 2.0 pour accentuer les pentes
USE_ORTHOPHOTO = False    # Mettre True + renseigner le chemin ci-dessous pour draper votre photo Google Earth
ORTHOPHOTO_PATH = ""      # Ex: r"C:\Users\...\TERRAIN_SEUL_GE_reglé.jpg"

# Emprise exacte de la grille MNT 2,5 m (repère local métrique)
X_MIN, Y_MIN, STEP = -81.5, -67.5, 2.5
NX, NY = 175, 97

# Données topographiques réelles compressées (Z en millimètres, int16 little-endian)
MNT_Z_B64 = (
    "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"
    "r25YLVyZUWWtnLOi+/JGy2ou/bL4dcXt8ttlw8qWl3YqTSupUaIpvlg0vCil8HHB8AJRfixvfe7dnEY547JFWdbMhRnH006kLEly"
    "J6TGMPCqJNIishfoq134cMgY6hI6GbQHewXPB7yBgYGb/kw/2d/A/8pH8X/1rwrwgvVCnFCzEB70BdL8ab5+3g2u1fZnlqFmo1lm"
    "Qa3NbCds9+1dnGxXofuKp6lvmp8cqB2MBheEBkZ2RK/EjsRbJywFwj4ZzYvMC9cJPQkc9S/y/eVZ4uxpT7Dus+6zXbG/ctRw/eE+"
    "527o2eueDgr/djKdqxyf7ePsDtt26zfLWIvNvMX0GYjYbNiofw/Jq9eu1fytHqxWq1YpPygWKvbJh8hTZFelLaXDJW9EQuEefg/e"
    "Ps5zdgCabAHrBpFCkEDbpv8X756t5la3rV62subKhVX6SvKKNsvvLF29JLpYW8Epp5VJSveWDCkpLf6jWFZ0sLBzoangRH7XfHle"
    "au7ynLPZ/2QNzMIy3Rm+dCLtW0qT5BcJx2M/IzUjxnCL8L6QJtQhdCRoCnYLng44An0CF/0+/2DYEdk+uq+x74z3idfo6+W/6g8H"
    "GgKRXQtQAuv8D30vvAzPHudb20wLYVKaaObxltsWjzXVdsJe3znHFXEf9NT0TfKbAtnBitCd8J/RjrGO8SVAfx+j+ZFF4V6hqcGF"
    "gfn+Eb79nrWuGY6Jtk1Wsy3Bvtixw3nEleO+7Pa5v7r4rr3ODk6DY4+9nn2hLdN63dLVIjFXm94bxxo9hr36X7rJOo92l+aHeoLa"
    "pTqgbKnUKXbKP8v6y+ZJKRKTmCk6K+jNd3IfsbewxrBeEpWEnUCJsUQXILH/U93SlWNWvqiKVj2rHAbaDlz+bumWJe7FMytalj8r"
    "PV/yqHh8cXHRt0JGYXVBzQJm/uq82nlYblnOtuxDWa8zO2XOz7CmZ6dFU7kpLZPnJQ6L94ymhreFBoZ2B1WQoscClkD3wBm/y9/P"
    "f8kX8P3lu+vN86LeVt6jnlLPF0+xl+z74Qv4V/lV/l++JF8LX9x7xWNxN3PybJvNlUadcbKpi7nKPMwywWqzbbZ/cAxz6dyrPS+9"
    "3f0TArODwdDh8MfIH7EVsYfRhuFlAbNf7L8O3CDxmbwaT0v3MGcX+1XrSNt4O8lBdw52lbuSXW1dOc42zkTHJztu32JrDu14yNIF"
    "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"
)

# 24 voiries réelles, voie ferrée CHF, 62 arbres DXF et courbes de niveau 1m/5m
GEOM_B64 = (
    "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"
    "OrT0"
)


# ------------------------------------------------------------------------------
# DÉCODAGE MNT & INTERPOLATION BILINÉAIRE EXACTE
# ------------------------------------------------------------------------------
def load_mnt_grid():
    raw_bytes = zlib.decompress(base64.b64decode(MNT_Z_B64))
    vals = struct.unpack(f"<{NX * NY}h", raw_bytes)
    grid = []
    for r in range(NY):
        row = vals[r * NX : (r + 1) * NX]
        grid.append([v / 1000.0 for v in row])
    return grid


def sample_z_reel(grid, x, y):
    """Altitude réelle exacte (m NGA) interpolée bilinéairement sur la grille 2,5 m."""
    fx = (x - X_MIN) / STEP
    fy = (y - Y_MIN) / STEP
    ix = max(0, min(NX - 2, int(math.floor(fx))))
    iy = max(0, min(NY - 2, int(math.floor(fy))))
    tx = max(0.0, min(1.0, fx - ix))
    ty = max(0.0, min(1.0, fy - iy))
    z00 = grid[iy][ix]
    z10 = grid[iy][ix + 1]
    z01 = grid[iy + 1][ix]
    z11 = grid[iy + 1][ix + 1]
    return (z00 * (1 - tx) * (1 - ty)
            + z10 * tx * (1 - ty)
            + z01 * (1 - tx) * ty
            + z11 * tx * ty)


def to_blend_z(z_reel):
    return (z_reel + Z_OFFSET) * EXAGGERATION_Z


# ------------------------------------------------------------------------------
# UTILITAIRES BLENDER 3.6 / 4.x / 5.0
# ------------------------------------------------------------------------------
def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)


def make_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def make_mat(name, rgba, roughness=0.55, metallic=0.0, alpha=1.0, emission=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (rgba[0], rgba[1], rgba[2], 1.0)
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = roughness
        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = metallic
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if emission > 0.0:
            em_key = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
            if em_key in bsdf.inputs:
                bsdf.inputs[em_key].default_value = (rgba[0], rgba[1], rgba[2], 1.0)
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission
    if alpha < 1.0:
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = 'BLENDED'
        elif hasattr(mat, "blend_method"):
            mat.blend_method = 'BLEND'
    mat.diffuse_color = (rgba[0], rgba[1], rgba[2], alpha)
    return mat


def make_terrain_hypsometric_mat():
    """Shader PBR réaliste du relief Arzew avec gradient altimétrique naturel + option orthophoto."""
    name = "Mat_MNT_Relief_Reel_Arzew"
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled");  bsdf.location = (300, 0)
    if "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = 0.90
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if USE_ORTHOPHOTO and ORTHOPHOTO_PATH and os.path.exists(ORTHOPHOTO_PATH):
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.location = (-100, 0)
        tex.image = bpy.data.images.load(ORTHOPHOTO_PATH, check_existing=True)
        tex.extension = 'EXTEND'
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        return mat

    # Gradient altimétrique réaliste (Plaine NE 20m -> Talus S2 25m -> Plateau 28m -> Colline Sud 35-44m)
    geom = nt.nodes.new("ShaderNodeNewGeometry");  geom.location = (-720, 120)
    sep  = nt.nodes.new("ShaderNodeSeparateXYZ");  sep.location  = (-520, 120)
    mr   = nt.nodes.new("ShaderNodeMapRange");     mr.location   = (-320, 120)
    mr.inputs["From Min"].default_value = to_blend_z(19.0)
    mr.inputs["From Max"].default_value = to_blend_z(43.0)
    mr.inputs["To Min"].default_value   = 0.0
    mr.inputs["To Max"].default_value   = 1.0

    ramp = nt.nodes.new("ShaderNodeValToRGB");     ramp.location = (-80, 160)
    cr = ramp.color_ramp
    cr.elements[0].position = 0.00; cr.elements[0].color = (0.46, 0.50, 0.42, 1.0)  # Plaine NE (+19-21 m)
    cr.elements[1].position = 0.25; cr.elements[1].color = (0.40, 0.48, 0.27, 1.0)  # Bas de talus végétalisé (+25 m)
    e2 = cr.elements.new(0.42);     e2.color = (0.64, 0.55, 0.40, 1.0)              # Plateau S2 (+28-29 m)
    e3 = cr.elements.new(0.68);     e3.color = (0.56, 0.44, 0.30, 1.0)              # Colline Sud (+35 m)
    e4 = cr.elements.new(1.00);     e4.color = (0.70, 0.62, 0.50, 1.0)              # Crête Sud-Ouest (+43 m)

    # Micro-relief naturel (Noise + Bump) pour réalisme visuel du sol
    noise = nt.nodes.new("ShaderNodeTexNoise");    noise.location = (-320, -160)
    noise.inputs["Scale"].default_value = 0.12
    noise.inputs["Detail"].default_value = 6.0
    bump  = nt.nodes.new("ShaderNodeBump");        bump.location  = (40, -160)
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.25

    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(geom.outputs["Position"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_poly_curve(name, pts_xyz, bevel_depth, mat, col, bevel_res=3, extrude=0.0):
    cu = bpy.data.curves.new(name=name, type='CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = bevel_depth
    cu.bevel_resolution = bevel_res
    cu.extrude = extrude
    cu.fill_mode = 'FULL'
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts_xyz) - 1)
    for i, (x, y, z) in enumerate(pts_xyz):
        sp.points[i].co = (x, y, z, 1.0)
    obj = bpy.data.objects.new(name, cu)
    obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_box(name, center_xyz, size_xyz, mat, col, rot_z_deg=0.0):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size_xyz), verts=bm.verts)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj.location = Vector(center_xyz)
    obj.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_3d_beacon(name, label, x, y, z_reel, mat_pin, mat_txt, col, pin_h=4.0):
    z_g = to_blend_z(z_reel)
    # Tige verticale + sphère repère
    mesh = bpy.data.meshes.new(f"{name}_Pin")
    obj = bpy.data.objects.new(f"{name}_Pin", mesh)
    bm = bmesh.new()
    ret1 = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.22, radius2=0.14, depth=pin_h)
    bmesh.ops.translate(bm, verts=ret1["verts"], vec=Vector((0, 0, pin_h * 0.5)))
    ret2 = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.55)
    bmesh.ops.translate(bm, verts=ret2["verts"], vec=Vector((0, 0, pin_h + 0.35)))
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.location = Vector((x, y, z_g))
    obj.data.materials.append(mat_pin)
    link_obj(obj, col)

    # Texte 3D lisible face à la caméra Google Earth
    fc = bpy.data.curves.new(type="FONT", name=f"{name}_Txt")
    fc.body = label
    fc.size = 2.1
    fc.align_x = 'CENTER'
    fc.align_y = 'BOTTOM'
    fc.extrude = 0.08
    tobj = bpy.data.objects.new(f"{name}_Txt", fc)
    tobj.location = Vector((x, y, z_g + pin_h + 1.2))
    tobj.rotation_euler = (math.radians(90), 0.0, math.radians(-12))
    tobj.data.materials.append(mat_txt)
    link_obj(tobj, col)


# ------------------------------------------------------------------------------
# 1. SURFACE MNT RÉELLE 2,5 m + COURBES DE NIVEAU 1 m / 5 m
# ------------------------------------------------------------------------------
def build_real_mnt(grid, contours, col, mats):
    mesh = bpy.data.meshes.new("MNT_Reel_Grille_2m5")
    obj = bpy.data.objects.new("MNT_Reel_Grille_2m5", mesh)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap_Orthophoto")

    w_tot = (NX - 1) * STEP
    h_tot = (NY - 1) * STEP
    vgrid = []
    for r in range(NY):
        y = Y_MIN + r * STEP
        row_v = []
        for c in range(NX):
            x = X_MIN + c * STEP
            z = to_blend_z(grid[r][c])
            row_v.append(bm.verts.new((x, y, z)))
        vgrid.append(row_v)

    for r in range(NY - 1):
        for c in range(NX - 1):
            f = bm.faces.new((vgrid[r][c], vgrid[r][c + 1], vgrid[r + 1][c + 1], vgrid[r + 1][c]))
            f.smooth = True
            for loop in f.loops:
                co = loop.vert.co
                u = (co.x - X_MIN) / w_tot
                v = (co.y - Y_MIN) / h_tot
                loop[uv_layer].uv = (u, v)

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mats["mnt"])
    link_obj(obj, col)

    # Socle / jupe de coupe géologique propre autour du bloc MNT
    z_base = to_blend_z(15.0)
    skirt_mesh = bpy.data.meshes.new("MNT_Jupe_Coupe_Terrain")
    skirt_obj = bpy.data.objects.new("MNT_Jupe_Coupe_Terrain", skirt_mesh)
    bms = bmesh.new()
    edges_border = []
    # Sud (r=0), Est (c=NX-1), Nord (r=NY-1), Ouest (c=0)
    ring_xy = (
        [(X_MIN + c * STEP, Y_MIN, grid[0][c]) for c in range(NX)] +
        [(X_MIN + (NX - 1) * STEP, Y_MIN + r * STEP, grid[r][NX - 1]) for r in range(1, NY)] +
        [(X_MIN + c * STEP, Y_MIN + (NY - 1) * STEP, grid[NY - 1][c]) for c in range(NX - 2, -1, -1)] +
        [(X_MIN, Y_MIN + r * STEP, grid[r][0]) for r in range(NY - 2, 0, -1)]
    )
    top_vs = [bms.verts.new((x, y, to_blend_z(zr))) for (x, y, zr) in ring_xy]
    bot_vs = [bms.verts.new((x, y, z_base)) for (x, y, zr) in ring_xy]
    m = len(ring_xy)
    for i in range(m):
        inext = (i + 1) % m
        bms.faces.new((bot_vs[i], bot_vs[inext], top_vs[inext], top_vs[i]))
    bms.normal_update(); bms.to_mesh(skirt_mesh); bms.free()
    skirt_obj.data.materials.append(mats["skirt"])
    link_obj(skirt_obj, col)

    # Courbes de niveau 3D (tous les 1 m et maîtresses tous les 5 m)
    for idx, (lvl, is_major, pts_xy) in enumerate(contours):
        z_c = to_blend_z(lvl) + (0.14 if is_major else 0.08)
        pts3 = [(px, py, z_c) for (px, py) in pts_xy]
        add_poly_curve(
            f"Courbe_{'5m' if is_major else '1m'}_{int(lvl)}m_{idx:02d}",
            pts3,
            bevel_depth=0.14 if is_major else 0.05,
            mat=mats["contour_major"] if is_major else mats["contour_minor"],
            col=col, bevel_res=2
        )


# ------------------------------------------------------------------------------
# 2. 24 VOIRIES RÉELLES, ARTÈRE S2 (PROFIL JAUNE) & VOIE FERRÉE CHF
# ------------------------------------------------------------------------------
def build_real_roads_and_rail(grid, voiries, rail, col, mats):
    artere_s2_set = {
        "Voirie_reelle_00", "Voirie_reelle_01", "Voirie_reelle_02", "Voirie_reelle_04",
        "Voirie_reelle_06", "Voirie_reelle_07", "Voirie_reelle_08", "Voirie_reelle_09",
        "Voirie_reelle_10", "Voirie_reelle_15", "Voirie_reelle_18", "Voirie_reelle_19",
    }
    highway_set = {"Voirie_reelle_12", "Voirie_reelle_14", "Voirie_reelle_22", "Voirie_reelle_23"}

    for oname, pts in voiries:
        pts3 = [(p[0], p[1], to_blend_z(p[2]) + 0.16) for p in pts]
        if oname in artere_s2_set:
            # Bordures + profil Artère S2 (1,0% -> 4,3% -> 7,3%)
            add_poly_curve(f"{oname}_Artere_S2", pts3, 0.30, mats["artere_yellow"], col, bevel_res=3)
        elif oname in highway_set:
            add_poly_curve(f"{oname}_Highway_2x2", pts3, 0.35, mats["asphalt_edge"], col, bevel_res=3)
        else:
            add_poly_curve(oname, pts3, 0.22, mats["road_other"], col, bevel_res=2)

    # Ruban d'axe continu doré pour l'Artère S2 (Giratoire +20,25 m -> Portail +26,75 m -> PK+40 +28,10 m)
    s2_axis_xy = [
        (202.0, 17.5), (185.0, 14.5), (168.0, 11.8), (150.0, 8.2),
        (132.0, 3.0),  (114.0, -3.5), (96.0, -9.2),  (86.0, -11.5),
        (74.0, -15.2), (55.0, -21.0), (30.0, -24.5), (0.0, -24.5),
    ]
    s2_axis_3d = [(x, y, to_blend_z(sample_z_reel(grid, x, y)) + 0.32) for (x, y) in s2_axis_xy]
    add_poly_curve("AXE_Artere_S2_Pente_1_43_73_pct", s2_axis_3d, 0.42, mats["gold_glow"], col, bevel_res=4)

    # Voie ferrée réelle CHF
    for oname, pts in rail:
        pts3 = [(p[0], p[1], to_blend_z(p[2]) + 0.20) for p in pts]
        add_poly_curve(oname, pts3, 0.26, mats["rail"], col, bevel_res=3)


# ------------------------------------------------------------------------------
# 3. BÂTI EXISTANT (POSTE S2 SUR SOCLE +1,51 m, STADE 100x60 m, 62 ARBRES)
# ------------------------------------------------------------------------------
def create_tree_mesh(mats):
    mesh = bpy.data.meshes.new("Mesh_Arbre_Reel_Arzew")
    bm = bmesh.new()
    rt = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.26, radius2=0.15, depth=4.0)
    bmesh.ops.translate(bm, verts=rt["verts"], vec=Vector((0, 0, 2.0)))
    for f in bm.faces:
        f.material_index = 0
    prev = set(bm.faces)
    rc = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=2.2)
    bmesh.ops.scale(bm, verts=rc["verts"], vec=Vector((1.0, 1.0, 0.72)))
    bmesh.ops.translate(bm, verts=rc["verts"], vec=Vector((0, 0, 4.7)))
    for f in bm.faces:
        if f not in prev:
            f.material_index = 1
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    mesh.materials.append(mats["trunk"])
    mesh.materials.append(mats["leaf"])
    return mesh


def build_existing_landmarks(grid, arbres, col, mats):
    # 1. Poste de Contrôle S2 existant (Seuil +28,26 m sur socle +1,51 m au-dessus du TN portail +26,75 m)
    # Implanté sur le plateau S2 juste au nord de l'Artère S2 (orienté parallèlement à la 2x2 : -24°)
    s2_x, s2_y = 82.0, 4.0
    z_seuil = 28.26
    z_tn_s2 = sample_z_reel(grid, s2_x, s2_y)
    h_socle = max(1.8, (z_seuil - (z_tn_s2 - 2.0)))
    add_box("Socle_Retenue_Poste_S2",
            (s2_x, s2_y, to_blend_z(z_seuil - h_socle * 0.5)),
            (28.0, 13.0, h_socle * EXAGGERATION_Z), mats["concrete"], col, rot_z_deg=-24.0)
    add_box("Batiment_Poste_Controle_S2_Existant",
            (s2_x, s2_y, to_blend_z(z_seuil + 2.3)),
            (22.0, 9.5, 4.6 * EXAGGERATION_Z), mats["s2_wall"], col, rot_z_deg=-24.0)

    # Portail / Poste de Garde S2 (PT-09 : TN +26,75 m)
    add_box("Portail_Poste_Garde_S2",
            (89.0, -10.5, to_blend_z(26.75 + 1.6)),
            (6.5, 4.0, 3.2 * EXAGGERATION_Z), mats["s2_wall"], col, rot_z_deg=-18.0)

    # 2. Stade de SONATRACH existant (100 x 60 m exact, orienté parallèlement à la 2x2 au nord de V13)
    st_x, st_y = 14.0, 152.0
    z_st = sample_z_reel(grid, st_x, st_y)
    add_box("Stade_SONATRACH_100x60m",
            (st_x, st_y, to_blend_z(z_st) + 0.12),
            (100.0, 60.0, 0.24), mats["stadium"], col, rot_z_deg=-24.0)
    # Lignes blanches réglementaires du stade
    add_box("Stade_Ligne_Mediane",
            (st_x, st_y, to_blend_z(z_st) + 0.27),
            (0.4, 58.0, 0.04), mats["white"], col, rot_z_deg=-24.0)

    # 3. Les 62 arbres réels levés au DXF (posés exactement sur le MNT)
    tree_mesh = create_tree_mesh(mats)
    for idx, (ax, ay, az_r) in enumerate(arbres):
        ob = bpy.data.objects.new(f"Arbre_Reel_DXF_{idx:02d}", tree_mesh)
        ob.location = Vector((ax, ay, to_blend_z(az_r)))
        link_obj(ob, col)


# ------------------------------------------------------------------------------
# 4. REPÈRES TOPOGRAPHIQUES OFFICIELS (TERRAIN_SEUL_GE_reglé.jpg)
# ------------------------------------------------------------------------------
def build_survey_markers(col, mats):
    markers = [
        ("PT01_Plaine_NE", "PLAINE NE\nTN +20,76 m (PT-01)",              235.0, 125.0, 20.76, "blue"),
        ("PT05_Highway",   "HIGHWAY (2x2)\nTN +21,73 m (PT-05)",           72.0,  66.0, 21.73, "org_deep"),
        ("Giratoire_NE",   "GIRATOIRE\n+20,25 m (plaine NE)",             202.0,  21.0, 20.25, "blue"),
        ("PT09_Portail",   "PORTAIL S2\nTN +26,75 m (PT-09)",              89.0, -11.5, 26.75, "green"),
        ("PT12_Seuil_S2",  "SEUIL S2 +28,26 m (PT-12)\nsocle +1,51 m",     82.0,   4.0, 28.26, "red"),
        ("PK40_Plateau",   "PK+40 : +28,10 m\n(plateau S2)",               70.0, -16.5, 28.10, "red"),
        ("Delta_Reel",     "Δ TERRAIN RÉEL S2↔NE\n7,50 m (seuils) / 5,99 m (TN)", 215.0, -8.0, 25.0, "red"),
    ]
    for code, lbl, x, y, zr, mkey in markers:
        add_3d_beacon(code, lbl, x, y, zr, mats[mkey], mats[mkey], col, pin_h=4.5)


# ------------------------------------------------------------------------------
# 5. ÉCLAIRAGE & 3 CAMÉRAS (DONT VUE EXACTE GOOGLE EARTH)
# ------------------------------------------------------------------------------
def build_lighting_and_cameras(col):
    sun_d = bpy.data.lights.new("Soleil_Arzew", type='SUN')
    sun_d.energy = 4.2
    sun_d.angle = math.radians(1.5)
    sun_o = bpy.data.objects.new("Soleil_Arzew", sun_d)
    sun_o.rotation_euler = (math.radians(46), math.radians(15), math.radians(-38))
    link_obj(sun_o, col)

    world = bpy.context.scene.world
    if world and world.use_nodes:
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.62, 0.77, 0.94, 1.0)
            bg.inputs[1].default_value = 0.80

    def add_cam(name, loc_xyz, target_xyz, lens=32.0):
        cd = bpy.data.cameras.new(name)
        cd.lens = lens; cd.clip_start = 0.5; cd.clip_end = 3000.0
        co = bpy.data.objects.new(name, cd)
        co.location = Vector(loc_xyz)
        co.rotation_euler = (Vector(target_xyz) - co.location).to_track_quat('-Z', 'Y').to_euler()
        return link_obj(co, col)

    # Caméra 1 : Angle oblique Google Earth (Sud -> Nord, exactement comme TERRAIN_SEUL_GE_reglé.jpg)
    cam_ge = add_cam("Cam_01_Vue_GoogleEarth_Exacte", (105.0, -140.0, to_blend_z(115.0)), (110.0, 48.0, to_blend_z(24.0)), lens=30.0)
    # Caméra 2 : Vue en plan zénithale (pour calage orthophoto)
    add_cam("Cam_02_Plan_Zenithal_MNT", (136.0, 52.5, to_blend_z(410.0)), (136.0, 52.5, to_blend_z(24.0)), lens=35.0)
    # Caméra 3 : Vue rasante Est -> Ouest montrant le dénivelé réel de 7,50 m (Giratoire -> S2)
    add_cam("Cam_03_Profil_Denivele_7m50", (275.0, 28.0, to_blend_z(44.0)), (82.0, 12.0, to_blend_z(25.0)), lens=38.0)

    bpy.context.scene.camera = cam_ge


# ------------------------------------------------------------------------------
# EXÉCUTION PRINCIPALE
# ------------------------------------------------------------------------------
def main():
    if CLEAR_SCENE:
        clear_scene()

    grid = load_mnt_grid()
    geoms = json.loads(zlib.decompress(base64.b64decode(GEOM_B64)).decode("utf-8"))

    c_mnt   = make_collection("01_MNT_Relief_Reel_2m5")
    c_roads = make_collection("02_Voiries_et_Rail_Reels")
    c_bati  = make_collection("03_Bati_Existant_S2_et_Stade")
    c_pts   = make_collection("04_Reperes_Topographiques_PT")
    c_cam   = make_collection("05_Eclairage_et_Cameras")

    mats = {
        "mnt":           make_terrain_hypsometric_mat(),
        "skirt":         make_mat("Mat_Coupe_Sol",         (0.32, 0.25, 0.19), roughness=0.95),
        "contour_minor": make_mat("Mat_Courbe_1m",         (0.28, 0.22, 0.18), roughness=0.80),
        "contour_major": make_mat("Mat_Courbe_5m_Maitre",  (0.60, 0.20, 0.07), roughness=0.50, emission=0.20),
        "asphalt_edge":  make_mat("Mat_Highway_2x2",       (0.14, 0.15, 0.17), roughness=0.85),
        "artere_yellow": make_mat("Mat_Artere_S2_Bordure", (0.25, 0.25, 0.27), roughness=0.82),
        "gold_glow":     make_mat("Mat_Artere_S2_Jaune",   (0.98, 0.78, 0.05), roughness=0.35, emission=0.65),
        "road_other":    make_mat("Mat_Voirie_Secondaire", (0.34, 0.34, 0.36), roughness=0.88),
        "rail":          make_mat("Mat_Voie_Ferree_CHF",   (0.45, 0.22, 0.10), roughness=0.70, metallic=0.45),
        "concrete":      make_mat("Mat_Socle_Beton_S2",    (0.62, 0.60, 0.56), roughness=0.82),
        "s2_wall":       make_mat("Mat_Poste_S2_Creme",    (0.86, 0.80, 0.68), roughness=0.75),
        "stadium":       make_mat("Mat_Stade_Gazon",       (0.12, 0.42, 0.14), roughness=0.90),
        "white":         make_mat("Mat_Blanc_Marquage",    (0.96, 0.96, 0.96), roughness=0.55),
        "trunk":         make_mat("Mat_Arbre_Tronc",       (0.34, 0.22, 0.12), roughness=0.92),
        "leaf":          make_mat("Mat_Arbre_Feuillage",   (0.14, 0.36, 0.12), roughness=0.82),
        "org_deep":      make_mat("Mat_Repere_Orange",     (0.60, 0.20, 0.07), roughness=0.40, emission=0.35),
        "red":           make_mat("Mat_Repere_Rouge",      (0.78, 0.08, 0.08), roughness=0.40, emission=0.45),
        "green":         make_mat("Mat_Repere_Vert",       (0.10, 0.52, 0.18), roughness=0.40, emission=0.35),
        "blue":          make_mat("Mat_Repere_Bleu",       (0.08, 0.35, 0.78), roughness=0.40, emission=0.35),
    }

    build_real_mnt(grid, geoms["contours"], c_mnt, mats)
    build_real_roads_and_rail(grid, geoms["voiries"], geoms["rail"], c_roads, mats)
    build_existing_landmarks(grid, geoms["arbres"], c_bati, mats)
    build_survey_markers(c_pts, mats)
    build_lighting_and_cameras(c_cam)

    # Ajuster l'affichage des vues 3D (clip_end = 3000 m pour couvrir les 435 m du MNT)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.clip_end = 3000.0
                    space.shading.type = 'MATERIAL'

    print("=" * 76)
    print("RELIEF RÉEL MNT (GRILLE 2,5 m — 16 975 SOMMETS) GÉNÉRÉ AVEC SUCCÈS !")
    print(f"Emprise : 435 x 240 m | Altitudes TN : 17,71 m à 44,28 m | Z_OFFSET = {Z_OFFSET} m")
    print("=" * 76)


if __name__ == "__main__":
    main()
