# ==============================================================================
# SCRIPT BLENDER 3D COMPLET — NOUVELLE IMPLANTATION « ZÉRO CONFLIT RÉSEAUX »
# PASSERELLE MÉTALLIQUE HAUBANÉE À 3 APPUIS (C1 – P1 – C2) SUR DXF SONATRACH RIZ
# ==============================================================================
# SONATRACH — Activité Liquéfaction & Séparation / DRI Arzew (Poste Contrôle S2)
# Architecture : Pont haubané dissymétrique acier S355 (L1 = 37,0 m + L2 = 75,0 m = 112,0 m)
# Source site  : "leve topographique arzew sonatrach callé ZI-ENCC + Ouvrages
#                 souterrains 26112026.dxf" (262 points ALT + 48 calques réseaux réels)
# Compatibilité : Blender 3.6, 4.0, 4.2, 4.3 et 5.0+ (EEVEE & Cycles, prêt F12)
#
# COLLECTIONS CRÉÉES :
#   - 01_MNT_Topo_RIZ_262pts          : Relief réel interpolé des 262 points ALT (semi-transparent F12)
#   - 02_Voirie_2x2_Rail_CHF_et_S2    : Highway 2x2 (0 poteau TPC!), Voie ferrée CHF, Poste S2 & Fosses
#   - 03_Reseaux_RIZ_48_Calques       : Les 48 réseaux réels non déplaçables du DXF RIZ (codes couleur F12)
#   - 04_Nouvelle_Passerelle_Haubanee : Tablier caisson mixte 112 m (H_libre >= 7 m), pylône A/H (28 m),
#                                       double nappe de haubans, liaison S2 & Tour d'accès Nord (PMR)
#   - 05_Fondations_3_Appuis_0Conflit : Uniquement 3 semelles vertes (C1, P1, C2) + cercles de garde
#                                       (bord semelle >= 6,4 m à C1 ; 14,0 m à P1 ; 8,0 m à C2 !)
#   - 06_Aire_Lancage_Nord_Vierge     : Zone d'assemblage & lançage métallique (0 patin sur réseau !)
#   - 07_Gabarit_Circulation_7m       : Trafic industriel (4,5 m & 6,5 m) passant librement sous le tablier
#   - 08_Ancienne_Esquisse_ENCC_Ghost : Emprise fantôme rouge de l'ancienne esquisse (15 appuis) pour
#                                       comparaison visuelle immédiate (masquable d'un clic dans l'Outliner)
#   - 09_Legende_HUD_et_Cameras       : Soleil + 4 caméras de présentation + Légende 3D fixe (F12)
#
# MODE D'EMPLOI :
#   1. Ouvrir Blender -> onglet "Scripting" -> "Open" -> sélectionner ce fichier .py.
#   2. Cliquer sur "Run Script" (Alt + P).
#   3. Appuyer sur F12 pour le rendu immédiat (ou Pavé Num 0 pour basculer entre les 4 caméras).
# ==============================================================================

import bpy
import bmesh
import math
import zlib
import base64
import json
import struct
from mathutils import Vector, Matrix

# ------------------------------------------------------------------------------
# PARAMÈTRES UTILISATEUR
# ------------------------------------------------------------------------------
CLEAR_SCENE                   = True
Z_OFFSET                      = -22.0   # Recentre l'altitude autour de 0 (0.0 = NGA réel)
ALPHA_TERRAIN                 = 0.56    # Transparence du MNT au rendu F12 (1.0 = opaque)
EMISSION_RESEAUX              = 1.85    # Éclat des 48 réseaux sous le terrain transparent
AFFICHER_ANCIENNE_ENCC_GHOST  = True    # True = affiche l'emprise rouge de l'ancienne esquisse ENCC
CREER_LEGENDE_HUD             = True    # True = cartouche légende 3D fixe face caméra (F12)

# Géométrie exacte de la nouvelle implantation 0-conflit (repère local DXF RIZ calé BATM.1)
AXE_X         = 21.0    # Décalage optimal +21,0 m SE (bord semelle >= 6,37 m de tout réseau)
Y_C1          = -2.0    # Culée Sud contrepoids (RIZ 732676.94, 782633.10) — d_UG bord = 6,37 m
Y_P1          = 35.0    # Pylône central haubané (RIZ 732693.33, 782666.27) — d_UG bord = 14,01 m
Y_C2          = 110.0   # Culée Nord + Tour PMR  (RIZ 732726.56, 782733.51) — d_UG bord = 8,04 m, d_HT = 11,72 m
Z_TABLIER_NGA = 29.80   # Tirant d'air libre >= 7,00 m au-dessus de la 2x2 (+22,5 m) et > 8,5 m sous HT GRTE
H_PYLONE      = 28.0    # Hauteur du pylône en A au-dessus du sol naturel à P1 (+22,42 m -> sommet +50,4 m)

X_MIN, Y_MIN, STEP = -50.0, -25.0, 2.5
NX, NY = 69, 57
RAIL_LINE = [[-50.0, 32.31], [120.0, 18.39]]

MNT_Z_B64 = (
    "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"
)

NETS_RIZ_B64 = (
    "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"
)

NET_STYLES = {
    "HY_42_BRUT": ("HY-42\" Brut SPM",                     (0.85, 0.03, 0.03), 0.54, -1.55),
    "HY_42_GZ3":  ("2e Pipe 42\" GZ3 -> GL1Z",             (1.00, 0.08, 0.08), 0.54, -1.60),
    "GAZ_RGG3":   ("Gaz RGG3 projete",                      (1.00, 0.42, 0.00), 0.34, -1.50),
    "EAU_INDUS":  ("Eau (30\" SEOR, 2x20\" UDE, D800/900)", (0.00, 0.48, 0.95), 0.30, -1.45),
    "INCENDIE":   ("Reseau Anti-Incendie",                  (0.95, 0.12, 0.32), 0.22, -1.30),
    "HTA_30KV":   ("HTA 30 kV (5 liaisons actives)",        (0.55, 0.05, 0.92), 0.18, -1.10),
    "ELEC_BT":    ("BT / Eclairage TPC / Terre",            (0.76, 0.22, 0.96), 0.14, -0.95),
    "TELECOM_FO": ("Telecom / Fibres (21 calques)",         (0.06, 0.78, 0.20), 0.12, -0.85),
    "BUSE":       ("Buses / Assainissement",                (0.48, 0.26, 0.12), 0.26, -1.80),
    "HT_220KV":   ("HT 60/220 kV GRTE projetee",            (0.96, 0.04, 0.52), 0.13, +16.5),
}


# ------------------------------------------------------------------------------
# UTILITAIRES GÉOMÉTRIQUES & MATÉRIAUX (COMPATIBLE BLENDER 3.6 -> 5.0+)
# ------------------------------------------------------------------------------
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
    return (grid[iy][ix] * (1 - tx) * (1 - ty)
            + grid[iy][ix + 1] * tx * (1 - ty)
            + grid[iy + 1][ix] * (1 - tx) * ty
            + grid[iy + 1][ix + 1] * tx * ty)


def bz(z_nga):
    return z_nga + Z_OFFSET


def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)
    for mt in list(bpy.data.materials):
        if mt.users == 0:
            bpy.data.materials.remove(mt)


def make_col(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def set_alpha_mode(mat, transp):
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED' if transp else 'DITHERED'
    elif hasattr(mat, "blend_method"):
        mat.blend_method = 'BLEND' if transp else 'OPAQUE'
        if hasattr(mat, "shadow_method"):
            mat.shadow_method = 'NONE' if transp else 'OPAQUE'


def make_mat(name, rgb, rough=0.45, metal=0.0, alpha=1.0, emission=0.0):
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


def make_shadeless(name, rgb, alpha=1.0, strength=1.15):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    em.inputs["Strength"].default_value = strength
    if alpha < 0.999:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(em.outputs["Emission"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
        set_alpha_mode(mat, True)
    else:
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        set_alpha_mode(mat, False)
    mat.diffuse_color = (rgb[0], rgb[1], rgb[2], alpha)
    return mat


def add_box(name, center, size, mat, col, rot_euler=(0, 0, 0), parent=None, no_shadow=False):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.location = Vector(center)
    obj.rotation_euler = rot_euler
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    if no_shadow and hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False
    col.objects.link(obj)
    return obj


def add_beam(name, v1, v2, rad, mat, col, sides=12):
    d = v2 - v1
    if d.length < 1e-4:
        return None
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


def add_rect_strut(name, v1, v2, wx, wy, mat, col):
    """Poutre caisson rectangulaire entre deux points 3D v1 et v2."""
    d = v2 - v1
    if d.length < 1e-4:
        return None
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((wx, wy, d.length)), verts=bm.verts)
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.location = (v1 + v2) * 0.5
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_curve(name, pts, rad, mat, col, res=3, closed=False):
    cu = bpy.data.curves.new(name=name, type='CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = rad
    cu.bevel_resolution = res
    cu.fill_mode = 'FULL'
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        sp.points[i].co = (x, y, z, 1.0)
    sp.use_cyclic_u = closed
    obj = bpy.data.objects.new(name, cu)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def add_circle_ring(name, cx, cy, z_val, radius, mat, col, tube_r=0.14):
    pts = [
        (cx + radius * math.cos(k / 48.0 * 2.0 * math.pi),
         cy + radius * math.sin(k / 48.0 * 2.0 * math.pi),
         z_val)
        for k in range(48)
    ]
    return add_curve(name, pts, tube_r, mat, col, res=3, closed=True)


# ------------------------------------------------------------------------------
# CONSTRUCTION DU MNT RÉEL & DE LA NOUVELLE PASSERELLE HAUBANÉE 0-CONFLIT
# ------------------------------------------------------------------------------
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
            f = bm.faces.new((vgrid[r][c], vgrid[r][c + 1], vgrid[r + 1][c + 1], vgrid[r + 1][c]))
            f.smooth = True
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(mat_mnt)
    if hasattr(obj, "visible_shadow") and ALPHA_TERRAIN < 0.99:
        obj.visible_shadow = False
    col.objects.link(obj)


def build_trapezoidal_box_deck(name, x_c, y0, y1, z_top, w_top, w_bot, h_box, m_steel, m_walk, m_org, m_glass, col):
    """Tablier caisson métallique aérodynamique trapézoïdal (S355) + platelage + garde-corps vitrés + liseré SONATRACH."""
    length = y1 - y0
    ym = 0.5 * (y0 + y1)

    mesh = bpy.data.meshes.new(f"{name}_Caisson_S355")
    obj = bpy.data.objects.new(f"{name}_Caisson_S355", mesh)
    bm = bmesh.new()
    ht, hb = w_top * 0.5, w_bot * 0.5
    v_s = [
        bm.verts.new((x_c - hb, y0, z_top - h_box)),
        bm.verts.new((x_c + hb, y0, z_top - h_box)),
        bm.verts.new((x_c + ht, y0, z_top - 0.12)),
        bm.verts.new((x_c - ht, y0, z_top - 0.12)),
    ]
    v_e = [
        bm.verts.new((x_c - hb, y1, z_top - h_box)),
        bm.verts.new((x_c + hb, y1, z_top - h_box)),
        bm.verts.new((x_c + ht, y1, z_top - 0.12)),
        bm.verts.new((x_c - ht, y1, z_top - 0.12)),
    ]
    bm.faces.new((v_s[0], v_s[3], v_s[2], v_s[1]))
    bm.faces.new((v_e[0], v_e[1], v_e[2], v_e[3]))
    for k in range(4):
        kn = (k + 1) % 4
        bm.faces.new((v_s[k], v_s[kn], v_e[kn], v_e[k]))
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(m_steel)
    col.objects.link(obj)

    add_box(f"{name}_Platelage", (x_c, ym, z_top - 0.05), (w_top - 0.30, length, 0.12), m_walk, col)
    for sgn in (-1.0, 1.0):
        add_box(f"{name}_Liseret_Org_{sgn:+.0f}", (x_c + sgn * (ht + 0.04), ym, z_top - 0.18), (0.10, length, 0.24), m_org, col)
        add_box(f"{name}_GardeCorps_Vitre_{sgn:+.0f}", (x_c + sgn * (ht - 0.12), ym, z_top + 0.70), (0.06, length, 1.35), m_glass, col, no_shadow=True)
        add_box(f"{name}_MainCourante_{sgn:+.0f}", (x_c + sgn * (ht - 0.12), ym, z_top + 1.40), (0.10, length, 0.08), m_steel, col)

    pm = bpy.data.meshes.new(f"{name}_Potelets")
    po = bpy.data.objects.new(f"{name}_Potelets", pm)
    bmp = bmesh.new()
    n_p = int(length / 4.0)
    for i in range(n_p + 1):
        yp = y0 + i * (length / n_p)
        for sgn in (-1.0, 1.0):
            ret = bmesh.ops.create_cube(bmp, size=1.0)
            bmesh.ops.scale(bmp, vec=Vector((0.08, 0.08, 1.42)), verts=ret["verts"])
            bmesh.ops.translate(bmp, vec=Vector((x_c + sgn * (ht - 0.12), yp, z_top + 0.71)), verts=ret["verts"])
    bmp.normal_update(); bmp.to_mesh(pm); bmp.free()
    po.data.materials.append(m_steel)
    col.objects.link(po)


def build_a_frame_pylon_and_stays(x_c, y_p1, z_ground, z_deck, h_pylon, y_c1, y_c2, m_pylon, m_org, m_cable, col):
    """Pylône haubané en A incliné de 7° vers le Sud + double nappe semi-harpe (4 arrière + 8 avant)."""
    z_top = z_ground + h_pylon
    y_apex = y_p1 - 3.2
    dx_base = 3.2
    dx_head = 0.65

    base_L = Vector((x_c - dx_base, y_p1, z_ground))
    base_R = Vector((x_c + dx_base, y_p1, z_ground))
    top_L  = Vector((x_c - dx_head, y_apex, z_top))
    top_R  = Vector((x_c + dx_head, y_apex, z_top))

    add_rect_strut("Pylone_P1_Jambe_Ouest", base_L, top_L, 0.95, 1.25, m_pylon, col)
    add_rect_strut("Pylone_P1_Jambe_Est",   base_R, top_R, 0.95, 1.25, m_pylon, col)

    t_dk = (z_deck - 1.5 - z_ground) / h_pylon
    add_rect_strut("Pylone_P1_Entretoise_Tablier", base_L.lerp(top_L, t_dk), base_R.lerp(top_R, t_dk), 0.90, 1.10, m_pylon, col)

    t_hi = 0.72
    add_rect_strut("Pylone_P1_Entretoise_Haute", base_L.lerp(top_L, t_hi), base_R.lerp(top_R, t_hi), 0.70, 0.80, m_pylon, col)
    add_box("Pylone_P1_Couronne_SONATRACH", (x_c, y_apex, z_top + 0.45), (2.4, 1.5, 1.1), m_org, col)

    n_fore = 8
    for i in range(n_fore):
        frac_y = 0.14 + (i / (n_fore - 1)) * 0.76
        y_anch = y_p1 + frac_y * (y_c2 - y_p1)
        t_p = 0.62 + (i / (n_fore - 1)) * 0.35
        add_beam(f"Hauban_Avant_O_{i+1}", base_L.lerp(top_L, t_p), Vector((x_c - 2.15, y_anch, z_deck - 0.25)), 0.065, m_cable, col, sides=8)
        add_beam(f"Hauban_Avant_E_{i+1}", base_R.lerp(top_R, t_p), Vector((x_c + 2.15, y_anch, z_deck - 0.25)), 0.065, m_cable, col, sides=8)

    n_back = 4
    for i in range(n_back):
        frac_y = 0.25 + (i / (n_back - 1)) * 0.55
        y_anch = y_p1 - frac_y * (y_p1 - y_c1)
        t_p = 0.68 + (i / (n_back - 1)) * 0.24
        add_beam(f"Hauban_Arriere_O_{i+1}", base_L.lerp(top_L, t_p), Vector((x_c - 2.15, y_anch, z_deck - 0.25)), 0.065, m_cable, col, sides=8)
        add_beam(f"Hauban_Arriere_E_{i+1}", base_R.lerp(top_R, t_p), Vector((x_c + 2.15, y_anch, z_deck - 0.25)), 0.065, m_cable, col, sides=8)

    for k, off_y in enumerate((0.0, 1.4)):
        t_top = 0.94 + k * 0.04
        add_beam(f"Hauban_Retenue_C1_O_{k+1}", base_L.lerp(top_L, t_top), Vector((x_c - 2.15, y_c1 + off_y, z_deck - 0.30)), 0.095, m_cable, col, sides=10)
        add_beam(f"Hauban_Retenue_C1_E_{k+1}", base_R.lerp(top_R, t_top), Vector((x_c + 2.15, y_c1 + off_y, z_deck - 0.30)), 0.095, m_cable, col, sides=10)


def build_north_access_tower(x_c, y_c2, z_ground, z_deck, m_steel, m_conc, m_glass, m_org, m_walk, col):
    """Tour d'accès Nord (Escalier large abrité + Ascenseur PMR vitré) en zone 100 % vierge."""
    h_tot = (z_deck - z_ground) + 2.8
    add_box("Tour_Nord_Palier_Haut", (x_c + 6.5, y_c2, z_deck - 0.15), (10.0, 4.4, 0.35), m_walk, col)
    add_box("Tour_Nord_Auvent",      (x_c + 10.5, y_c2 + 1.5, z_deck + 2.95), (19.0, 8.8, 0.22), m_org, col)

    ax_e, ay_e = x_c + 6.5, y_c2 + 3.6
    add_box("Ascenseur_PMR_Socle", (ax_e, ay_e, z_ground + 0.25), (3.6, 3.6, 0.5), m_conc, col)
    add_box("Ascenseur_PMR_Cage",  (ax_e, ay_e, z_ground + h_tot * 0.5), (3.0, 3.0, h_tot), m_glass, col, no_shadow=True)
    for dx in (-1.55, 1.55):
        for dy in (-1.55, 1.55):
            add_box(f"Ascenseur_Poteau_{dx:+.1f}_{dy:+.1f}", (ax_e + dx, ay_e + dy, z_ground + h_tot * 0.5), (0.22, 0.22, h_tot), m_steel, col)

    z_mid = 0.5 * (z_ground + z_deck)
    add_box("Escalier_Palier_Inter", (x_c + 19.2, y_c2 + 1.8, z_mid), (3.0, 6.2, 0.28), m_walk, col)
    add_rect_strut("Escalier_Volee_Haute", Vector((x_c + 10.8, y_c2 + 0.4, z_deck - 0.15)), Vector((x_c + 18.2, y_c2 + 0.4, z_mid)), 0.30, 2.4, m_steel, col)
    add_rect_strut("Escalier_Volee_Basse", Vector((x_c + 18.2, y_c2 + 3.2, z_mid)), Vector((x_c + 10.8, y_c2 + 3.2, z_ground + 0.15)), 0.30, 2.4, m_steel, col)
    for px in (x_c + 10.5, x_c + 19.6):
        for py in (y_c2 - 1.5, y_c2 + 4.8):
            add_beam(f"Tour_Poteau_{px:.1f}_{py:.1f}", Vector((px, py, z_ground)), Vector((px, py, z_deck + 2.9)), 0.20, m_steel, col)


def build_hud(cam, col):
    cam.data.clip_start = min(cam.data.clip_start, 0.2)
    d = 2.50
    ren = bpy.context.scene.render
    asp = float(ren.resolution_x) / max(1.0, float(ren.resolution_y))
    vw = d * (cam.data.sensor_width / max(10.0, cam.data.lens))
    vh = vw / asp
    cw = vw * 0.305
    rh = cw * 0.082
    items = [
        ("NOUVELLE", "NOUVELLE HAUBANEE (3 appuis : C1, P1, C2)", (0.04, 0.65, 0.38)),
        ("LANCAGE",  "Aire lancage Nord vierge (0 patin reseau)", (0.14, 0.42, 0.88)),
        ("OLD_ENCC", "Ancienne esquisse ENCC (15 appuis, 14 KO)", (0.85, 0.15, 0.15)),
        ("HY_42",    "2 x 42\" Hydrocarbures (Brut + GZ3->GL1Z)", (0.90, 0.04, 0.04)),
        ("RGG3",     "Gaz RGG3 projete (non deplacable)",         (1.00, 0.42, 0.00)),
        ("EAU",      "Eau (30\" SEOR, 2x20\" UDE, D800/900)",     (0.00, 0.48, 0.95)),
        ("HTA",      "HTA 30 kV (5 actives) & BT TPC",            (0.58, 0.08, 0.92)),
        ("FO",       "Telecom / Fibres (21 calques S2)",          (0.06, 0.78, 0.20)),
        ("HT",       "HT 60/220 kV GRTE projetee (d_HT=11,7m)",   (0.96, 0.04, 0.52)),
    ]
    hh = rh * 1.9
    fh = rh * 1.35
    ch = hh + len(items) * rh + fh + rh * 0.45
    cx = 0.5 * vw - vw * 0.02 - 0.5 * cw
    cy = 0.5 * vh - vh * 0.03 - 0.5 * ch

    root = bpy.data.objects.new("HUD_Legende_Solution_Zero_Conflit", None)
    root.parent = cam
    root.location = Vector((cx, cy, -d))
    col.objects.link(root)

    m_bg = make_shadeless("Mat_HUD_Bg", (0.02, 0.04, 0.03), 0.90, 0.9)
    m_bd = make_shadeless("Mat_HUD_Bd", (0.05, 0.62, 0.38), 1.0, 1.1)
    m_hd = make_shadeless("Mat_HUD_Hd", (0.03, 0.32, 0.22), 0.96, 1.0)
    m_wh = make_shadeless("Mat_HUD_Wh", (0.98, 0.98, 0.97), 1.0, 1.2)
    m_am = make_shadeless("Mat_HUD_Am", (0.98, 0.82, 0.45), 1.0, 1.15)

    add_box("HUD_Border", (0, 0, -0.004), (cw + 0.012, ch + 0.012, 0.001), m_bd, col, parent=root, no_shadow=True)
    add_box("HUD_Panel",  (0, 0, -0.002), (cw, ch, 0.001), m_bg, col, parent=root, no_shadow=True)
    ty = 0.5 * ch
    add_box("HUD_Header", (0, ty - 0.5 * hh, 0.0), (cw, hh, 0.001), m_hd, col, parent=root, no_shadow=True)

    def txt(nm, body, x, y, sz, mat, al='LEFT'):
        fc = bpy.data.curves.new(type="FONT", name=nm)
        fc.body = body; fc.size = sz; fc.align_x = al; fc.align_y = 'CENTER'
        ob = bpy.data.objects.new(nm, fc); ob.parent = root; ob.location = Vector((x, y, 0.003))
        ob.data.materials.append(mat)
        if hasattr(ob, "visible_shadow"): ob.visible_shadow = False
        col.objects.link(ob)

    txt("HUD_T1", "PROPOSITION 0-CONFLIT — POSTE S2 ARZEW", 0, ty - hh * 0.32, rh * 0.50, m_wh, 'CENTER')
    txt("HUD_T2", "Haubanee S355 (37 + 75 m) · Bord semelle >= 6,4 m", 0, ty - hh * 0.74, rh * 0.36, m_am, 'CENTER')

    yc = ty - hh - rh * 0.65
    for k, lbl, rgb in items:
        msw = make_shadeless(f"Mat_HUD_Sw_{k}", rgb, 1.0, 1.4)
        add_box(f"HUD_Sw_{k}", (-0.5 * cw + cw * 0.08, yc, 0.002), (cw * 0.09, rh * 0.44, 0.002), msw, col, parent=root, no_shadow=True)
        txt(f"HUD_Lb_{k}", lbl, -0.5 * cw + cw * 0.15, yc, rh * 0.40, m_wh, 'LEFT')
        yc -= rh

    txt("HUD_Ft", "CONDITION S0 : Ouvrage FIXE (H_libre 7 m) — si 14 m -> Option 0", 0, -0.5 * ch + fh * 0.5, rh * 0.31, m_am, 'CENTER')


# ------------------------------------------------------------------------------
# EXÉCUTION PRINCIPALE
# ------------------------------------------------------------------------------
def main():
    if CLEAR_SCENE:
        clear_scene()

    grid = load_mnt()
    nets_data = json.loads(zlib.decompress(base64.b64decode(NETS_RIZ_B64)).decode("utf-8"))

    c_mnt    = make_col("01_MNT_Topo_RIZ_262pts")
    c_site   = make_col("02_Voirie_2x2_Rail_CHF_et_S2")
    c_nets   = make_col("03_Reseaux_RIZ_48_Calques")
    c_bridge = make_col("04_Nouvelle_Passerelle_Haubanee")
    c_found  = make_col("05_Fondations_3_Appuis_0Conflit")
    c_launch = make_col("06_Aire_Lancage_Nord_Vierge")
    c_traf   = make_col("07_Gabarit_Circulation_7m")
    c_ghost  = make_col("08_Ancienne_Esquisse_ENCC_Ghost")
    c_cam    = make_col("09_Legende_HUD_et_Cameras")

    m_mnt     = make_mat("Mat_MNT_RIZ",          (0.66, 0.58, 0.46), 0.90, 0.0, ALPHA_TERRAIN)
    m_road    = make_mat("Mat_Chaussee_2x2",     (0.15, 0.16, 0.18), 0.85, 0.0, 0.68)
    m_tpc     = make_mat("Mat_TPC_Libre",        (0.45, 0.47, 0.49), 0.85, 0.0, 0.65)
    m_rail    = make_mat("Mat_Rail_CHF",         (0.32, 0.22, 0.14), 0.70, 0.45)
    m_s2      = make_mat("Mat_Poste_S2",         (0.86, 0.80, 0.68), 0.75)
    m_conc    = make_mat("Mat_Beton_Arme",       (0.64, 0.62, 0.59), 0.80)
    m_steel   = make_mat("Mat_Acier_S355_Blanc", (0.76, 0.79, 0.82), 0.32, 0.78)
    m_pylon   = make_mat("Mat_Pylone_S355_Dark", (0.14, 0.18, 0.22), 0.35, 0.82)
    m_walk    = make_mat("Mat_Platelage_Resine", (0.24, 0.28, 0.30), 0.72)
    m_org     = make_mat("Mat_SONATRACH_Orange", (0.93, 0.42, 0.05), 0.35, 0.15)
    m_glass   = make_mat("Mat_Vitrage_Bleu",     (0.22, 0.58, 0.78), 0.08, 0.15, 0.42)
    m_cable   = make_mat("Mat_Haubans_PEHD",     (0.95, 0.95, 0.92), 0.25, 0.55, 1.0, 0.18)
    m_ok      = make_mat("Mat_0Conflit_Vert",    (0.04, 0.65, 0.35), 0.35, 0.0, 1.0, 0.38)
    m_ok_ring = make_mat("Mat_Garde_Verte",      (0.05, 0.78, 0.42), 0.35, 0.0, 0.85, 0.60)
    m_blue    = make_mat("Mat_Aire_Lancage",     (0.10, 0.42, 0.90), 0.45, 0.0, 0.32, 0.25)
    m_ghost   = make_mat("Mat_Ancienne_ENCC",    (0.90, 0.12, 0.12), 0.45, 0.0, 0.22, 0.20)
    m_truck   = make_mat("Mat_Camion_Indus",     (0.92, 0.68, 0.06), 0.35, 0.25)

    # 1. MNT réel 262 points
    build_mnt(grid, c_mnt, m_mnt)

    # 2. Highway 2x2, Rail CHF, Poste S2 & Fosses
    z_hw = sample_z(grid, AXE_X, 46.0)
    add_box("Highway_2x2_SO", (35.0, 44.2, bz(z_hw) + 0.06), (170.0, 12.66, 0.14), m_road, c_site, no_shadow=True)
    add_box("Highway_TPC",    (35.0, 51.6, bz(z_hw) + 0.09), (170.0,  2.14, 0.16), m_tpc,  c_site, no_shadow=True)
    add_box("Highway_2x2_NE", (35.0, 56.8, bz(z_hw) + 0.08), (170.0,  8.31, 0.14), m_road, c_site, no_shadow=True)
    add_curve("Voie_Ferree_CHF", [(p[0], p[1], bz(sample_z(grid, p[0], p[1])) + 0.20) for p in RAIL_LINE], 0.25, m_rail, c_site)

    add_box("Poste_Controle_S2_Socle", (-0.8, -5.0, bz(26.2)), (20.0, 9.0, 2.8), m_conc, c_site)
    add_box("Poste_Controle_S2_Bati",  (-0.8, -5.0, bz(29.8)), (17.5, 7.6, 4.6), m_s2,   c_site)
    add_box("Fosses_S2_Evitees",       (13.5,  1.5, bz(24.5)), ( 6.5, 5.0, 1.5), m_conc, c_site)

    # 3. Les 48 calques réseaux réels du nouveau DXF SONATRACH RIZ (émissifs prêts F12)
    cat_mats = {k: make_mat(f"Mat_RIZ_{k}", rgb, 0.28, 0.15, 1.0, EMISSION_RESEAUX) for k, (_, rgb, _, _) in NET_STYLES.items()}
    for idx_n, net in enumerate(nets_data):
        cat = net["cat"]
        _, _, rad, dz = NET_STYLES[cat]
        mat_n = cat_mats[cat]
        safe_nm = "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in net["name"])[:42]
        for s_i, seg in enumerate(net["segs"]):
            pts3 = [(px, py, bz(sample_z(grid, px, py) + dz)) for px, py in seg]
            add_curve(f"RIZ_{idx_n:02d}_{safe_nm}_{s_i}", pts3, rad, mat_n, c_nets, res=3)

    # 4. NOUVELLE PASSERELLE HAUBANÉE 0-CONFLIT (Axe X = +21,0 m · 37 m + 75 m = 112 m)
    z_dk = bz(Z_TABLIER_NGA)
    z_c1 = bz(sample_z(grid, AXE_X, Y_C1))
    z_p1 = bz(sample_z(grid, AXE_X, Y_P1))
    z_c2 = bz(sample_z(grid, AXE_X, Y_C2))

    build_trapezoidal_box_deck(
        "Tablier_Haubane_112m", AXE_X, Y_C1 - 1.5, Y_C2 + 1.5, z_dk,
        w_top=4.20, w_bot=2.60, h_box=1.45,
        m_steel=m_steel, m_walk=m_walk, m_org=m_org, m_glass=m_glass, col=c_bridge
    )

    build_a_frame_pylon_and_stays(
        AXE_X, Y_P1, z_p1, z_dk, H_PYLONE, Y_C1, Y_C2,
        m_pylon=m_pylon, m_org=m_org, m_cable=m_cable, col=c_bridge
    )

    add_box("Culee_Sud_C1_Massif_Contrepoids", (AXE_X, Y_C1 - 0.5, 0.5 * (z_c1 + z_dk - 1.45)), (4.6, 4.6, max(2.0, (z_dk - 1.45) - z_c1)), m_conc, c_bridge)
    add_rect_strut("Liaison_Sud_Vers_S2", Vector((AXE_X - 2.0, Y_C1 - 2.0, z_dk - 0.35)), Vector((7.8, -4.8, bz(27.7))), 0.65, 3.4, m_steel, c_bridge)
    add_box("Liaison_Sud_Palier_S2", (8.2, -4.8, bz(27.6)), (3.5, 3.8, 0.45), m_walk, c_bridge)

    add_box("Culee_Nord_C2_Futs", (AXE_X, Y_C2, 0.5 * (z_c2 + z_dk - 1.45)), (4.0, 2.2, (z_dk - 1.45) - z_c2), m_conc, c_bridge)
    build_north_access_tower(AXE_X, Y_C2, z_c2, z_dk, m_steel, m_conc, m_glass, m_org, m_walk, c_bridge)

    # 5. UNIQUEMENT 3 FONDATIONS VERTES 0-CONFLIT + CERCLES DE GARDE (C1, P1, C2)
    found_specs = [
        ("Fondation_C1_Contrepoids_5m", AXE_X, Y_C1, z_c1, 5.0, 5.0, 6.4),
        ("Fondation_P1_Pylone_5m5",     AXE_X, Y_P1, z_p1, 5.5, 5.5, 14.0),
        ("Fondation_C2_TourNord_4m5",   AXE_X, Y_C2, z_c2, 4.5, 4.5, 8.0),
    ]
    for nm, fx, fy, fz, wx, wy, r_clear in found_specs:
        add_box(nm, (fx, fy, fz - 1.45), (wx, wy, 1.10), m_ok, c_found)
        add_circle_ring(f"Garde_{nm}", fx, fy, fz + 0.15, min(r_clear, 8.5), m_ok_ring, c_found, tube_r=0.14)

    # 6. AIRE D'ASSEMBLAGE & LANÇAGE MÉTALLIQUE NORD (100 % VIERGE : d_UG=20m, d_HT=18,3m)
    z_ln = bz(sample_z(grid, 66.0, 115.0))
    add_box("Aire_Assemblage_Lancage_Nord", (66.0, 115.0, z_ln + 0.08), (42.0, 16.5, 0.14), m_blue, c_launch, no_shadow=True)
    add_box("Troncon_Preassemble_15m",      (62.0, 115.0, z_ln + 1.45), (15.0,  4.0, 1.45), m_steel, c_launch)
    add_box("Banc_Lancage_Verins",          (62.0, 115.0, z_ln + 0.45), (16.0,  4.6, 0.70), m_org,   c_launch)

    # 7. GABARIT CIRCULATION SOUS TABLIER (H_libre >= 7,00 m au-dessus de la 2x2)
    add_box("Camion_Indus_H4m5",    (AXE_X - 18.0, 44.2, bz(z_hw) + 2.25), (12.0, 2.6, 4.5), m_truck, c_traf)
    add_box("Transport_Lourd_H6m5", (AXE_X + 16.0, 56.8, bz(z_hw) + 3.25), (14.0, 3.2, 6.5), m_org,   c_traf)

    # 8. ANCIENNE ESQUISSE ENCC FANTÔME (masquable d'un clic dans l'Outliner)
    if AFFICHER_ANCIENNE_ENCC_GHOST:
        z_old = bz(27.30)
        add_box("Ancienne_ENCC_Travee_Rejetee", (0.0,  33.4, z_old),       (4.2, 66.8, 2.2), m_ghost, c_ghost, no_shadow=True)
        add_box("Ancienne_ENCC_RampeU_Sud",     (29.0, 66.5, z_old - 1.2), (54.0, 3.4, 1.8), m_ghost, c_ghost, no_shadow=True)
        add_box("Ancienne_ENCC_RampeU_Nord",    (45.0, 77.0, z_old - 2.6), (24.0, 3.4, 1.8), m_ghost, c_ghost, no_shadow=True)

    # 9. ÉCLAIRAGE, 4 CAMÉRAS & LÉGENDE 3D HUD FIXE
    sd = bpy.data.lights.new("Soleil_Arzew", type='SUN')
    sd.energy = 4.2
    so = bpy.data.objects.new("Soleil_Arzew", sd)
    so.rotation_euler = (math.radians(44), math.radians(16), math.radians(-38))
    c_cam.objects.link(so)

    def add_cam(nm, loc, tgt, lens=28.0):
        cd = bpy.data.cameras.new(nm)
        cd.lens = lens; cd.clip_start = 0.2; cd.clip_end = 2500.0
        co = bpy.data.objects.new(nm, cd)
        co.location = Vector(loc)
        co.rotation_euler = (Vector(tgt) - co.location).to_track_quat('-Z', 'Y').to_euler()
        c_cam.objects.link(co)
        return co

    cam1 = add_cam("Cam_01_Perspective_Haubanee",     (112.0, -32.0, bz(72.0)),  (26.0, 56.0, bz(28.0)), 27.0)
    add_cam("Cam_02_Zoom_Pylone_P1_et_48_Reseaux",    (76.0,   14.0, bz(46.0)),  (22.0, 52.0, bz(26.0)), 30.0)
    add_cam("Cam_03_Plan_Comparatif_Top",             (28.0,   54.0, bz(225.0)), (28.0, 54.0, bz(22.5)), 34.0)
    add_cam("Cam_04_Vue_Chaussee_2x2_Gabarit_7m",     (-32.0,  46.0, bz(29.0)),  (21.0, 48.0, bz(31.0)), 26.0)
    bpy.context.scene.camera = cam1

    if CREER_LEGENDE_HUD:
        build_hud(cam1, c_cam)

    if hasattr(bpy.context.scene, "cycles"):
        bpy.context.scene.cycles.transparent_max_bounces = max(12, bpy.context.scene.cycles.transparent_max_bounces)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for sp in area.spaces:
                if sp.type == 'VIEW_3D':
                    sp.clip_end = 2500.0
                    sp.shading.type = 'MATERIAL'

    print("=" * 80)
    print("NOUVELLE PASSERELLE HAUBANÉE 0-CONFLIT (3 APPUIS C1-P1-C2) GÉNÉRÉE AVEC SUCCÈS !")
    print(f"  Axe = +{AXE_X:.1f} m SE | Travées = {Y_P1-Y_C1:.1f} m + {Y_C2-Y_P1:.1f} m | {len(nets_data)} réseaux RIZ actifs.")
    print("  -> Appuyez sur F12 (Render Image) ou masquez '08_Ancienne_Esquisse_ENCC_Ghost'.")
    print("=" * 80)


if __name__ == "__main__":
    main()
