# ==============================================================================
# SCRIPT BLENDER 3D COMPLET — NOUVEAU FOND DXF SONATRACH RIZ (26/11/2026)
# 48 CALQUES RÉSEAUX RÉELS + MNT 262 POINTS + PASSERELLE ENCC (P1–P15, G1–G6)
# ==============================================================================
# SONATRACH — Activité Liquéfaction & Séparation / DRI Arzew (Poste Contrôle S2)
# Source exacte : "leve topographique arzew sonatrach callé ZI-ENCC + Ouvrages
#                 souterrains 26112026.dxf" (calé sur BATM.1 = 732659, 782644 ; -26,30°)
# Compatibilité : Blender 3.6, 4.0, 4.2, 4.3 et 5.0+ (EEVEE & Cycles, prêt F12)
#
# COLLECTIONS CRÉÉES :
#   - 01_MNT_Topo_RIZ_262pts        : Relief réel interpolé des 262 points ALT du DXF RIZ
#   - 02_Voirie_2x2_Rail_CHF_et_S2  : Highway 2x2, Voie ferrée CHF, Poste S2 (+27,98 m)
#   - 03_Passerelle_ENCC_Superposee : Galerie 25 m + Travée 38,77 m + Auvent orange + Rampe U + Ascenseur
#   - 04_Appuis_Semelles_P1_P15     : 15 appuis calés au cm près (rouge = collision sur réseaux RIZ)
#   - 05_Reseaux_RIZ_48_Calques     : LES 48 CALQUES RÉELS DU DXF SONATRACH RIZ (dont 2x42", RGG3,
#                                     30" SEOR, 2x20" UDE, Ø800 Chelef, Ø900 Fergoug, 5x30kV, 21 FO/Telecom,
#                                     Anti-incendie et HT 60/220 kV GRTE projetée) — émissifs prêts F12 !
#   - 06_Zones_Grutage_G1_G6        : 6 emprises 10x10 m + R=26 m drapés sur le MNT RIZ
#   - 07_Convoi_Gabarit_14m         : Chaudière GNL + enveloppe choc vertical 14,00 m
#   - 08_Legende_HUD_et_Cameras     : Soleil + 3 caméras + Légende 3D fixe face caméra (F12)
# ==============================================================================

import bpy
import bmesh
import math
import zlib
import base64
import json
import struct
from mathutils import Vector, Matrix

CLEAR_SCENE      = True
Z_OFFSET         = -22.0   # Recentre l'altitude autour de 0 (0.0 = altitudes NGA réelles)
ALPHA_TERRAIN    = 0.56    # Terrain semi-transparent au rendu F12 pour voir les 48 réseaux
EMISSION_RESEAUX = 1.85    # Éclat des 48 réseaux sous le terrain transparent
CREER_LEGENDE_HUD = True   # Légende 3D fixe parentée à la caméra active

X_MIN, Y_MIN, STEP = -50.0, -25.0, 2.5
NX, NY = 69, 57
RAIL_LINE = [[-50.0, 32.31], [120.0, 18.39]]

# MNT réel 2,5 m issu des 262 points ALT du DXF SONATRACH RIZ (uint16 mm)
MNT_Z_B64 = (
    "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"
)

# Les 48 calques réseaux réels du corridor S2 extraits du DXF SONATRACH RIZ (26/11/2026)
NETS_RIZ_B64 = (
    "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"
)

# Palette officielle codes couleur (RVB, rayon m, profondeur schématique sous TN — rappel: Z non certifié!)
NET_STYLES = {
    "HY_42_BRUT": ("HY-42\" Brut SPM",              (0.85, 0.03, 0.03), 0.54, -1.55),
    "HY_42_GZ3":  ("NOUVEAU: 42\" GZ3 -> GL1Z",     (1.00, 0.08, 0.08), 0.54, -1.60),
    "GAZ_RGG3":   ("Gaz RGG3 projete",               (1.00, 0.42, 0.00), 0.34, -1.50),
    "EAU_INDUS":  ("Eau (30\" SEOR, 2x20\" UDE, D800/900)", (0.00, 0.48, 0.95), 0.30, -1.45),
    "INCENDIE":   ("Reseau Anti-Incendie",           (0.95, 0.12, 0.32), 0.22, -1.30),
    "HTA_30KV":   ("HTA 30 kV (5 liaisons actives)", (0.55, 0.05, 0.92), 0.18, -1.10),
    "ELEC_BT":    ("BT / Eclairage TPC / Terre",     (0.76, 0.22, 0.96), 0.14, -0.95),
    "TELECOM_FO": ("Telecom / Fibres (21 calques)",  (0.06, 0.78, 0.20), 0.12, -0.85),
    "BUSE":       ("Buses / Assainissement",         (0.48, 0.26, 0.12), 0.26, -1.80),
    "HT_220KV":   ("HT 60/220 kV GRTE projetee",     (0.96, 0.04, 0.52), 0.12, +16.5),
}


def load_mnt():
    raw = zlib.decompress(base64.b64decode(MNT_Z_B64))
    vals = struct.unpack(f"<{NX * NY}H", raw)
    return [[vals[r * NX + c] / 1000.0 for c in range(NX)] for r in range(NY)]


def sample_z(grid, x, y):
    fx = (x - X_MIN) / STEP
    fy = (y - Y_MIN) / STEP
    ix = max(0, min(NX - 2, int(math.floor(fx))))
    iy = max(0, min(NY - 2, int(math.floor(fy))))
    tx = max(0.0, min(1.0, fx - ix))
    ty = max(0.0, min(1.0, fy - iy))
    return (grid[iy][ix]*(1-tx)*(1-ty) + grid[iy][ix+1]*tx*(1-ty)
            + grid[iy+1][ix]*(1-tx)*ty + grid[iy+1][ix+1]*tx*ty)


def bz(z_reel):
    return z_reel + Z_OFFSET


def encc_xy(xd, yd):
    return (xd - 81.50, yd - 23.11)


def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for col in list(bpy.data.collections): bpy.data.collections.remove(col)
    for m in list(bpy.data.meshes):
        if m.users == 0: bpy.data.meshes.remove(m)
    for mt in list(bpy.data.materials):
        if mt.users == 0: bpy.data.materials.remove(mt)


def make_col(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def set_alpha_mode(mat, transp):
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED' if transp else 'DITHERED'
    elif hasattr(mat, "blend_method"):
        mat.blend_method = 'BLEND' if transp else 'OPAQUE'


def make_mat(name, rgb, rough=0.5, metal=0.0, alpha=1.0, emission=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
        if "Roughness" in bsdf.inputs: bsdf.inputs["Roughness"].default_value = rough
        if "Metallic" in bsdf.inputs:  bsdf.inputs["Metallic"].default_value = metal
        if "Alpha" in bsdf.inputs:     bsdf.inputs["Alpha"].default_value = alpha
        if emission > 0.0:
            k = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
            if k in bsdf.inputs: bsdf.inputs[k].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
            if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = emission
    set_alpha_mode(mat, alpha < 0.999)
    mat.diffuse_color = (rgb[0], rgb[1], rgb[2], alpha)
    return mat


def make_shadeless(name, rgb, alpha=1.0, strength=1.1):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em  = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    em.inputs["Strength"].default_value = strength
    if alpha < 0.999:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(em.outputs["Emission"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
        set_alpha_mode(mat, True)
    else:
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        set_alpha_mode(mat, False)
    mat.diffuse_color = (rgb[0], rgb[1], rgb[2], alpha)
    return mat


def add_box(name, center, size, mat, col, parent=None, no_shadow=False):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.location = Vector(center)
    if mat: obj.data.materials.append(mat)
    if parent: obj.parent = parent
    if no_shadow and hasattr(obj, "visible_shadow"): obj.visible_shadow = False
    col.objects.link(obj)
    return obj


def add_beam(name, v1, v2, rad, mat, col, sides=10):
    d = v2 - v1
    if d.length < 1e-4: return None
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=rad, radius2=rad, depth=d.length)
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.location = (v1 + v2) * 0.5
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_curve(name, pts, rad, mat, col, res=3):
    cu = bpy.data.curves.new(name=name, type='CURVE')
    cu.dimensions = '3D'; cu.bevel_depth = rad; cu.bevel_resolution = res; cu.fill_mode = 'FULL'
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        sp.points[i].co = (x, y, z, 1.0)
    obj = bpy.data.objects.new(name, cu)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def build_mnt(grid, col, mat_mnt):
    mesh = bpy.data.meshes.new("MNT_SONATRACH_RIZ_262pts")
    obj = bpy.data.objects.new("MNT_SONATRACH_RIZ_262pts", mesh)
    bm = bmesh.new()
    vgrid = []
    for r in range(NY):
        y = Y_MIN + r * STEP
        vgrid.append([bm.verts.new((X_MIN + c * STEP, y, bz(grid[r][c]))) for c in range(NX)])
    for r in range(NY - 1):
        for c in range(NX - 1):
            f = bm.faces.new((vgrid[r][c], vgrid[r][c+1], vgrid[r+1][c+1], vgrid[r+1][c]))
            f.smooth = True
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(mat_mnt)
    if hasattr(obj, "visible_shadow") and ALPHA_TERRAIN < 0.99:
        obj.visible_shadow = False
    col.objects.link(obj)


def build_truss(name, p1, p2, w, h, nb, m_st, m_dk, col):
    ps, pe = Vector(p1), Vector(p2)
    ax = pe - ps; u = ax.normalized()
    sd = Vector((-u.y, u.x, 0)).normalized(); up = Vector((0, 0, 1))
    hw = w * 0.5; th = 0.45
    mesh = bpy.data.meshes.new(f"{name}_Tablier")
    obj = bpy.data.objects.new(f"{name}_Tablier", mesh)
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in (ps-sd*hw-up*th, ps+sd*hw-up*th, ps+sd*hw, ps-sd*hw)]
    ve = [bm.verts.new(c) for c in (pe-sd*hw-up*th, pe+sd*hw-up*th, pe+sd*hw, pe-sd*hw)]
    bm.faces.new((vs[0], vs[3], vs[2], vs[1])); bm.faces.new((ve[0], ve[1], ve[2], ve[3]))
    for k in range(4):
        kn = (k + 1) % 4; bm.faces.new((vs[k], vs[kn], ve[kn], ve[k]))
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(m_dk); col.objects.link(obj)

    tm = bpy.data.meshes.new(f"{name}_Treillis")
    to = bpy.data.objects.new(f"{name}_Treillis", tm)
    bmt = bmesh.new()
    def strut(a, b, r=0.07):
        d = b - a
        if d.length < 1e-4: return
        ret = bmesh.ops.create_cone(bmt, cap_ends=True, segments=6, radius1=r, radius2=r, depth=d.length)
        rm = Vector((0,0,1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.transform(bmt, matrix=Matrix.Translation((a+b)*0.5) @ rm, verts=ret["verts"])
    for sgn in (-1.0, 1.0):
        off = sd * (hw * sgn)
        pb = [ps + ax*(i/nb) + off for i in range(nb+1)]
        pt = [ps + ax*(i/nb) + off + up*h for i in range(nb+1)]
        strut(pb[0], pb[-1], 0.10); strut(pt[0], pt[-1], 0.10)
        for i in range(nb+1):
            strut(pb[i], pt[i], 0.065)
            if i < nb: strut(pb[i], pt[i+1] if i%2==0 else pb[i+1], 0.06)
    bmt.normal_update(); bmt.to_mesh(tm); bmt.free()
    to.data.materials.append(m_st); col.objects.link(to)


def build_hud(cam, col):
    cam.data.clip_start = min(cam.data.clip_start, 0.2)
    d = 2.50
    ren = bpy.context.scene.render
    asp = float(ren.resolution_x) / max(1.0, float(ren.resolution_y))
    vw = d * (cam.data.sensor_width / max(10.0, cam.data.lens))
    vh = vw / asp
    cw = vw * 0.295; rh = cw * 0.088
    items = list(NET_STYLES.items())
    hh = rh * 1.75; fh = rh * 1.15; ch = hh + len(items)*rh + fh + rh*0.5
    cx = 0.5*vw - vw*0.02 - 0.5*cw
    cy = 0.5*vh - vh*0.03 - 0.5*ch

    root = bpy.data.objects.new("HUD_Legende_RIZ_48_Reseaux", None)
    root.parent = cam; root.location = Vector((cx, cy, -d))
    col.objects.link(root)

    m_bg  = make_shadeless("Mat_HUD_Bg",  (0.03, 0.025, 0.022), 0.88, 0.9)
    m_bd  = make_shadeless("Mat_HUD_Bd",  (0.85, 0.32, 0.04),   1.0,  1.1)
    m_hd  = make_shadeless("Mat_HUD_Hd",  (0.45, 0.12, 0.02),   0.96, 1.0)
    m_wh  = make_shadeless("Mat_HUD_Wh",  (0.98, 0.96, 0.94),   1.0,  1.2)
    m_cr  = make_shadeless("Mat_HUD_Cr",  (0.98, 0.78, 0.52),   1.0,  1.1)

    add_box("HUD_Border", (0,0,-0.004), (cw+0.012, ch+0.012, 0.001), m_bd, col, root, True)
    add_box("HUD_Panel",  (0,0,-0.002), (cw, ch, 0.001), m_bg, col, root, True)
    ty = 0.5 * ch
    add_box("HUD_Header", (0, ty - 0.5*hh, 0.0), (cw, hh, 0.001), m_hd, col, root, True)

    def txt(nm, body, x, y, sz, mat, al='LEFT'):
        fc = bpy.data.curves.new(type="FONT", name=nm)
        fc.body = body; fc.size = sz; fc.align_x = al; fc.align_y = 'CENTER'
        ob = bpy.data.objects.new(nm, fc); ob.parent = root; ob.location = Vector((x, y, 0.003))
        ob.data.materials.append(mat)
        if hasattr(ob, "visible_shadow"): ob.visible_shadow = False
        col.objects.link(ob)

    txt("HUD_T1", "DXF SONATRACH RIZ (26/11/2026)", 0, ty - hh*0.34, rh*0.52, m_wh, 'CENTER')
    txt("HUD_T2", "48 reseaux dans le corridor S2 (0 deplacable)", 0, ty - hh*0.75, rh*0.36, m_cr, 'CENTER')

    yc = ty - hh - rh*0.7
    for k, (lbl, rgb, _, _) in items:
        msw = make_shadeless(f"Mat_HUD_Sw_{k}", rgb, 1.0, 1.4)
        add_box(f"HUD_Sw_{k}", (-0.5*cw + cw*0.09, yc, 0.002), (cw*0.10, rh*0.44, 0.002), msw, col, root, True)
        txt(f"HUD_Lb_{k}", lbl, -0.5*cw + cw*0.17, yc, rh*0.42, m_wh, 'LEFT')
        yc -= rh
    txt("HUD_Ft", "Profondeurs Z non certifiees (33 a Z=0, 4 aberrantes) — S1 requis", 0, -0.5*ch + fh*0.5, rh*0.31, m_cr, 'CENTER')


def main():
    if CLEAR_SCENE: clear_scene()
    grid = load_mnt()
    nets_data = json.loads(zlib.decompress(base64.b64decode(NETS_RIZ_B64)).decode("utf-8"))

    c_mnt    = make_col("01_MNT_Topo_RIZ_262pts")
    c_site   = make_col("02_Voirie_2x2_Rail_CHF_et_S2")
    c_bridge = make_col("03_Passerelle_ENCC_Superposee")
    c_piers  = make_col("04_Appuis_Semelles_P1_P15")
    c_nets   = make_col("05_Reseaux_RIZ_48_Calques")
    c_cranes = make_col("06_Zones_Grutage_G1_G6")
    c_convoy = make_col("07_Convoi_Gabarit_14m")
    c_cam    = make_col("08_Legende_HUD_et_Cameras")

    m_mnt   = make_mat("Mat_MNT_RIZ",         (0.66, 0.58, 0.46), 0.90, 0.0, ALPHA_TERRAIN)
    m_road  = make_mat("Mat_Chaussee_2x2",    (0.15, 0.16, 0.18), 0.85, 0.0, 0.68)
    m_rail  = make_mat("Mat_Rail_CHF",        (0.32, 0.22, 0.14), 0.70, 0.45)
    m_s2    = make_mat("Mat_Poste_S2",        (0.86, 0.80, 0.68), 0.75)
    m_conc  = make_mat("Mat_Beton",           (0.64, 0.62, 0.59), 0.80)
    m_st    = make_mat("Mat_Acier_Galva",     (0.46, 0.49, 0.53), 0.38, 0.82)
    m_stdk  = make_mat("Mat_Acier_Sombre",    (0.14, 0.16, 0.19), 0.40, 0.85)
    m_dk    = make_mat("Mat_Tablier",         (0.28, 0.30, 0.33), 0.72)
    m_org   = make_mat("Mat_Orange_SONATRACH",(0.93, 0.42, 0.05), 0.35, 0.15)
    m_red   = make_mat("Mat_HSE_Rouge",       (0.85, 0.06, 0.06), 0.35, 0.0, 1.0, 0.45)
    m_warn  = make_mat("Mat_HSE_Orange",      (0.92, 0.46, 0.04), 0.40, 0.0, 1.0, 0.25)
    m_ok    = make_mat("Mat_HSE_Vert",        (0.10, 0.60, 0.20), 0.40, 0.0, 1.0, 0.25)
    m_crz   = make_mat("Mat_Zone_Grue",       (0.88, 0.08, 0.08), 0.50, 0.0, 0.34)
    m_g14   = make_mat("Mat_Gabarit_14m",     (0.95, 0.10, 0.08), 0.20, 0.0, 0.24)
    m_inox  = make_mat("Mat_Chaudiere_GNL",   (0.76, 0.78, 0.80), 0.22, 0.92)

    # 1. MNT réel 262 points
    build_mnt(grid, c_mnt, m_mnt)

    # 2. Highway 2x2, Rail CHF & Poste S2
    z_hw = sample_z(grid, 0.0, 44.5)
    add_box("Highway_2x2_SO", (35.0, 44.2, bz(z_hw) + 0.06), (170.0, 12.66, 0.14), m_road, c_site, no_shadow=True)
    add_box("Highway_2x2_NE", (35.0, 56.8, bz(z_hw) + 0.08), (170.0,  8.31, 0.14), m_road, c_site, no_shadow=True)
    add_curve("Voie_Ferree_CHF", [(p[0], p[1], bz(sample_z(grid, p[0], p[1])) + 0.20) for p in RAIL_LINE], 0.25, m_rail, c_site)
    add_box("Poste_Controle_S2_Socle", (0.0, -4.8, bz(26.2)), (22.0, 9.5, 2.8), m_conc, c_site)
    add_box("Poste_Controle_S2_Bati",  (0.0, -4.8, bz(29.8)), (18.0, 7.6, 4.6), m_s2, c_site)

    # 3. Passerelle ENCC superposée (Galerie 25 m + Travée 38,77 m + Auvent orange + Rampe U)
    z_dk = 27.30
    build_truss("01_Galerie_S2_25m",      (0.0,  0.0, bz(z_dk)), (0.0, 25.0, bz(z_dk)), 3.6, 2.5, 12, m_st, m_dk, c_bridge)
    build_truss("02_Travee_38m77",        (0.0, 25.0, bz(z_dk)), (0.0, 66.8, bz(z_dk)), 4.4, 2.7, 18, m_stdk, m_dk, c_bridge)
    add_box("03_Auvent_SONATRACH",        (0.0, 45.9, bz(z_dk + 3.0)), (5.2, 42.0, 0.25), m_org, c_bridge)
    build_truss("04_Rampe_U_Sud",         (2.0, 66.8, bz(z_dk)), (56.5, 65.4, bz(24.7)), 3.3, 2.1, 20, m_st, m_dk, c_bridge)
    build_truss("05_Rampe_U_DemiTour",    (56.5, 65.4, bz(24.7)), (56.5, 75.9, bz(23.9)), 3.3, 2.1, 4, m_st, m_dk, c_bridge)
    build_truss("06_Rampe_U_Nord",        (56.5, 75.9, bz(23.9)), (33.0, 77.3, bz(22.4)), 3.3, 2.1, 10, m_st, m_dk, c_bridge)

    # 4. Les 15 appuis P1–P15 calés sur le nouveau DXF RIZ
    piers = [
        ("P01", 81.83, 27.14, "WARN", 2.8, False), ("P02", 81.83, 36.24, "WARN", 2.8, False),
        ("P03", 81.50, 48.30, "WARN", 3.2, True),  ("P04", 81.50, 60.77, "OK",   3.2, True),
        ("P05", 81.50, 74.73, "FAIL", 3.6, True),  ("P06", 81.50, 84.94, "FAIL", 3.6, True),
        ("P07", 86.63, 89.90, "FAIL", 2.9, False), ("P08",100.61, 89.52, "FAIL", 2.9, False),
        ("P09",112.61, 89.22, "FAIL", 2.9, False), ("P10",124.60, 88.93, "FAIL", 2.9, False),
        ("P11",136.59, 88.50, "FAIL", 2.9, False), ("P12",143.39, 93.10, "FAIL", 2.9, False),
        ("P13",138.70, 98.60, "FAIL", 2.9, False), ("P14",129.02, 99.28, "FAIL", 2.9, False),
        ("P15",117.32,100.28, "FAIL", 2.9, False),
    ]
    for code, xd, yd, st, fw, is_dbl in piers:
        lx, ly = encc_xy(xd, yd)
        zg = sample_z(grid, lx, ly)
        zt = z_dk - 0.45 if yd <= 86.5 else (27.0 - 0.045 * max(0.0, lx))
        mf = m_red if st == "FAIL" else (m_warn if st == "WARN" else m_ok)
        add_box(f"Semelle_{code}", (lx, ly, bz(zg - 1.65)), (fw, fw, 0.70), mf, c_piers)
        if is_dbl:
            for sgn in (-1.4, 1.4):
                add_beam(f"Pilier_{code}_{sgn}", Vector((lx+sgn, ly, bz(zg-1.3))), Vector((lx+sgn*1.3, ly, bz(zt))), 0.30, m_stdk, c_piers)
        else:
            add_beam(f"Pilier_{code}", Vector((lx, ly, bz(zg-1.3))), Vector((lx, ly, bz(max(zg, zt)))), 0.32, m_conc, c_piers)

    # 5. Les 48 calques réseaux réels du nouveau DXF SONATRACH RIZ (émissifs prêts F12!)
    cat_mats = {k: make_mat(f"Mat_RIZ_{k}", rgb, 0.28, 0.15, 1.0, EMISSION_RESEAUX) for k, (_, rgb, _, _) in NET_STYLES.items()}
    for idx_n, net in enumerate(nets_data):
        cat = net["cat"]
        _, _, rad, dz = NET_STYLES[cat]
        mat_n = cat_mats[cat]
        safe_nm = "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in net["name"])[:42]
        for s_i, seg in enumerate(net["segs"]):
            pts3 = [(px, py, bz(sample_z(grid, px, py) + dz)) for px, py in seg]
            add_curve(f"RIZ_{idx_n:02d}_{safe_nm}_{s_i}", pts3, rad, mat_n, c_nets, res=3)

    # 6. Zones de grutage G1–G6 + Cercle R=26 m
    for gid, xd, yd in [("G1",65,38),("G2",98,40),("G3",65,71),("G4",65,94),("G5",106,94.5),("G6",106,118.5)]:
        lx, ly = encc_xy(xd, yd)
        zg = sample_z(grid, lx, ly)
        add_box(f"Zone_Grue_{gid}", (lx, ly, bz(zg) + 0.12), (10.0, 10.0, 0.08), m_crz, c_cranes, no_shadow=True)
    cpts = [(26*math.cos(k/64*2*math.pi), 44.4 + 26*math.sin(k/64*2*math.pi), bz(sample_z(grid, 26*math.cos(k/64*2*math.pi), 44.4 + 26*math.sin(k/64*2*math.pi))) + 0.25) for k in range(65)]
    add_curve("Cercle_Portee_R26m", cpts, 0.14, m_org, c_cranes)

    # 7. Convoi 14 m sur Highway 2x2
    add_box("Gabarit_Convoi_14m_Choc", (0.0, 44.2, bz(z_hw + 7.0)), (14.0, 7.5, 14.0), m_g14, c_convoy, no_shadow=True)
    add_beam("Chaudiere_GNL", Vector((-28.0, 44.2, bz(z_hw+3.8))), Vector((-13.0, 44.2, bz(z_hw+3.8))), 2.3, m_inox, c_convoy, sides=20)

    # 8. Éclairage, 3 caméras et Légende 3D HUD fixe
    sd = bpy.data.lights.new("Soleil_Arzew", type='SUN'); sd.energy = 4.0
    so = bpy.data.objects.new("Soleil_Arzew", sd); so.rotation_euler = (math.radians(46), math.radians(15), math.radians(-35))
    c_cam.objects.link(so)

    def add_cam(nm, loc, tgt, lens=28.0):
        cd = bpy.data.cameras.new(nm); cd.lens = lens; cd.clip_start = 0.2; cd.clip_end = 2500.0
        co = bpy.data.objects.new(nm, cd); co.location = Vector(loc)
        co.rotation_euler = (Vector(tgt) - co.location).to_track_quat('-Z', 'Y').to_euler()
        c_cam.objects.link(co)
        return co

    cam1 = add_cam("Cam_01_Globale_RIZ_48_Reseaux", (92.0, -48.0, bz(78.0)), (18.0, 56.0, bz(23.0)), 28.0)
    add_cam("Cam_02_Zoom_RampeU_Faisceau_NE", (95.0, 46.0, bz(48.0)), (32.0, 71.0, bz(22.5)), 32.0)
    add_cam("Cam_03_Plan_Orthographique", (20.0, 48.0, bz(215.0)), (20.0, 48.0, bz(22.5)), 35.0)
    bpy.context.scene.camera = cam1

    if CREER_LEGENDE_HUD:
        build_hud(cam1, c_cam)

    if hasattr(bpy.context.scene, "cycles"):
        bpy.context.scene.cycles.transparent_max_bounces = max(12, bpy.context.scene.cycles.transparent_max_bounces)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for sp in area.spaces:
                if sp.type == 'VIEW_3D':
                    sp.clip_end = 2500.0; sp.shading.type = 'MATERIAL'

    print("=" * 78)
    print(f"SCÈNE 3D DXF SONATRACH RIZ (26/11/2026) GÉNÉRÉE : {len(nets_data)} CALQUES RÉSEAUX RÉELS !")
    print("=" * 78)


if __name__ == "__main__":
    main()
