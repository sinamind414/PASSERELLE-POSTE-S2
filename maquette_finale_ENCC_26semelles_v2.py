# ==============================================================================
# SCRIPT BLENDER 3D COMPLET (V2) — VERSION FINALE ENCC (01/12/2026) + CHEMIN DE FER 3D
# 26 SEMELLES ENCC + PROFIL EN LONG COVADIS (+28,55 m) + 48 RÉSEAUX RIZ RÉELS
# ==============================================================================
# SONATRACH — Activité Liquéfaction & Séparation / DRI Arzew (Poste Contrôle S2)
# Sources exactes 1:1 (calage 0,00 mm) :
#   1) "plan d'implantation des fonations avec passerrelle.dxf" (ENCC, 01/12/2026, Ind. A)
#   2) "profil en long passerelle.dxf" (ENCC / Covadis, 01/12/2026, Ligne rouge +28,55 m)
#   3) "leve topographique arzew sonatrach callé ZI-ENCC + Ouvrages souterrains 26112026.dxf"
# Compatibilité : Blender 3.6, 4.0, 4.2, 4.3 et 5.0+ (EEVEE & Cycles, prêt F12)
#
# COLLECTIONS CRÉÉES :
#   - 01_MNT_Topo_RIZ_262pts           : Relief réel interpolé des 262 points ALT (semi-transparent F12)
#   - 02_Voirie_2x2_Rail_CHF_et_S2     : Highway 2x2 (montrant T05 sur la chaussée SW & T06 sur TPC!),
#                                        Voie ferrée CHF, Poste S2 (+27,46 m) et Fosses S2
#   - 03_Reseaux_RIZ_48_Calques        : Les 48 réseaux réels non déplaçables du corridor S2 (émissifs F12)
#   - 04_Semelles_ENCC_01-12_26_Appuis : LES 26 SEMELLES EXACTES DU DXF ENCC (24 × 5,50×1,50 m + 2 × 1,50×1,50 m)
#                                        colorées par diagnostic :
#                                        • ROUGE   (11/26) : Coupure physique directe à 0,00 m (T06, RS01-08, RN06-07)
#                                        • ORANGE  ( 6/26) : Dans l'emprise de fouille <= 1,00 m (T07, T08, T09, DT01, RN04-05)
#                                        • MAGENTA ( 1/26) : T05 implantée EN PLEINE CHAUSSÉE SW 2x2 !
#                                        • JAUNE   ( 6/26) : Servitude 42" Brut / Rail CHF / HT GRTE / Ø 900 (T01-03, DT02, RN02-03)
#                                        • VERT    ( 2/26) : Hors réseau tracé > 2,5 m (T04 près rail, RN01)
#   - 05_Poteaux_HEA_et_Passerelle_ENCC: Tous les poteaux HEA160 extraits du DXF + tablier selon profil Covadis
#                                        (Rampe +2,88 % de +27,46 à +28,55 m sur 37,94 m, palier +28,55 m jusqu'à
#                                        82,86 m) + Rampe en U décalée au NE (s ≈ 79,8 à 86,2 m) + bloc Ascenseur
#   - 06_Zones_Conflits_et_Gabarit_14m : Enveloppe rouge de choc Convoi 14 m (déficit ~9 m) + marqueurs collisions
#   - 07_Legende_HUD_et_Cameras        : Soleil + 4 caméras d'audit + Légende 3D HUD fixe face caméra (F12)
#
# MODE D'EMPLOI :
#   1. Ouvrir Blender -> onglet "Scripting" -> "Open" -> sélectionner ce fichier .py.
#   2. Cliquer sur "Run Script" (Alt + P).
#   3. Appuyer sur F12 (Render Image) pour le visuel d'audit prêt à présenter !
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
CLEAR_SCENE             = True
Z_OFFSET                = -22.0   # Recentre l'altitude autour de 0 (0.0 = NGA réel)
ALPHA_TERRAIN           = 0.52    # Transparence du MNT au rendu F12 pour voir les collisions sous-sol
EMISSION_RESEAUX        = 1.90    # Éclat des 48 réseaux sous le terrain transparent
AFFICHER_CONVOI_14M     = True    # Affiche la collision verticale avec le gabarit 14 m (+28,55 vs +36,5 m)
AFFICHER_MARQUEURS_CHOC = True    # Affiche des anneaux rouges verticaux au-dessus des 11 coupures directes & T05
CREER_LEGENDE_HUD       = True    # Cartouche légende 3D fixe parentée à la caméra active

X_MIN, Y_MIN, STEP = -50.0, -25.0, 2.5
NX, NY = 69, 57
RAIL_LINE = [[-50.0, 32.31], [120.0, 18.39]]

MNT_Z_B64 = (
    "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"
)

NETS_RIZ_B64 = (
    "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"
)

# Les 26 semelles exactes extraites du DXF ENCC du 01/12/2026 (coordonnées locales calées BATM.1)
FOOTINGS_B64 = (
    "eNqVl81uXDcMhd9l1hcXEn9EKjvHHqBB46SY2NkYhhG0QNFdmzirou/eQ0k2ribFFHfnM+AMP5HUofzw9+GP3w5vDncpH5bD71//"
    "jL9PV5+PR8hvz1+ev3/DJ5+Op8/v7u5v4sNfn78e3jzoqikvtJLp43L46/sX/MjDg6+kdcmrFnpcQnFdeE1N0WrC+EZ166oIIsX9"
    "8fGf5ZWCdlLwkhkQPEGksmQCRGNIYMiCz1pWlfhC9aFaoEBtGXgnA5WFeFWqM0T2hWj1HKlsrRVSVs4jc6KQJL00ShTBBrklkQsk"
    "1++PV6cNRTZdGBjbUiAty8JB4Z0i88JB4S2tZAtJwl2yRzD6NFHoBYrTx6ubp7fvP17/vC2ILZLXRD4XhHyRhNza+5I8orxJVCBT"
    "SJPcJVMEE+QWpVwqyP3dU7rdYviieeUo8RYDh9S0Fu4UqIDSmvm1DVBJB5NQhCrkFsIuQNydjh+uf3rKEwfqUXBSPmuNa3ycKffW"
    "FEhax12RUkOp9HERrxGbZJ5U30tishjuAp3dFxTbGJ0ZJckR5KMRuYQyHiXhEqHEM0jdCZJwHo/D+lQSx3g6hqByK4nDTBzJaq8J"
    "lxJSSm8W5xrBtWyn9fRpY2Snq9tfjk/3F4Ykl7XABBxjKduaZF0r3MpsVY+DZ1ul65KG5uJBk1PUCfHedfI849AOHFhAUQqcPLWI"
    "cEzYmEXW1gdUYWgfmmGnqKj3tmHahi5nOLwHx4GTAyflCcdecKjflNqsI7SVrgeOWWudveCYnuHIDhw4Fe6IVRxyu3RgepUtsmeK"
    "1cIKmq7Fu+bCbdyazyHeh6az0dEdNHCnIh44lrc0FTSgLGvVODs8TYa2oXGFPG54g8NpuhSfWcoeFoyxtNI0w3iFEYwxcyQ3j2yC"
    "MY67XlZPQ7N6pOckoTHGXZPLjGM7cDRKTYHDU23gxpVqpC85aqEY46HDG0OztjnJsUwj3lWbTmfV8R04BfMbtlWxI7djrOCjVh1p"
    "SwhxPjQPbdI9plkj4mnovB3jm+3j6eZ4++7p7uP96bIFloIXibQrM+2nApOuEgzaSoQ461psaOf2vRqljXiO8Wq2PTPRZaYfXzL4"
    "bSaUGymmtiGHavs8t+1cLDZk0+lFV+gwx8GkQ0/r+/Thf7x5ftHgIsUwoCDic9fwKmhXpr40qUnNXZZYE/G+KL1nuViw1OmVB5aL"
    "xvwf7zxk6DxcfR5q7wBFxgwPWbqkzpPbexTRNjSf8fA+Htx5LY1Hnec779oAnPTljnctQ8Olg4BbNxFvQ9NZty6a848zDUfUOBt+"
    "UGy2RNdmuNXrsMDQWJZpaDIPAm3LFfFmNbS4zkS6jwgbQ2MtwwaJ5pXRjAXruzUtVsTQPjR5DoJu0gz/7PKsZ2XfNlWLW5N03qUe"
    "H78+c2BKXXMempwid7dsxFvXNv3rBBjb99LoMLnM74wBI4nGu2JoGpqcI3nt/0Fgmrv2GjCP/wIAwJGQ"
)

# Tous les poteaux HEA160 uniques extraits du DXF ENCC du 01/12/2026 (ModelSpace + blocs YRD)
COLUMNS_B64 = (
    "eNo1ktkNAzEIRBuykLlxLVH6byNc+VntE4ZhgM+HQfUgA8n7no/DZWl8kZhBPpTfa0kG71mjSgdF9HBFdaJohRw+qYJHEO6VKXyt"
    "UbmjFkcRuFOT1I4hxKILH+dE2sLUOmpTCb1zESdq2rn4jx4XuFL9o4HxCYLr5Y4IjOxEPtbm+LO3riRqoVGVlps/VCxStSWrNVJU"
    "X5rVsLPxlmO7qY0nLrxb1fXBoziRHYaMuubAwiGejbqKFHvYyGv6TjaNka8RJkvwyCtHMeMbfaVmZFl9leP5vu1Uf/qKzTffchrJ"
    "IVvfcnQe2Tat/dxKMkbsdOwVc4+2pjcspDtc52ITXX+R/QiI0foLL+bZefoLKyaS9RdcfPv2yl+k39x7bP/qzb7THNK+NgOuXRmE"
    "4/C1Nk9Cc37Um1eyOam6ZCDFPhJiT+L913oo5N/vD/uYqx8="
)

NET_STYLES = {
    "HY_42_BRUT": ("HY-42\" Brut SPM (T01/T02: 3,5m)",      (0.85, 0.03, 0.03), 0.54, -1.55),
    "HY_42_GZ3":  ("2e Pipe 42\" GZ3 -> GL1Z",              (1.00, 0.08, 0.08), 0.54, -1.60),
    "GAZ_RGG3":   ("Gaz RGG3 projete (T08: 0,62 m)",        (1.00, 0.42, 0.00), 0.34, -1.50),
    "EAU_INDUS":  ("Eau (D900 RN06-07: 0m · UDE: 0,32m)",   (0.00, 0.48, 0.95), 0.32, -1.45),
    "INCENDIE":   ("Reseau Anti-Incendie",                  (0.95, 0.12, 0.32), 0.22, -1.30),
    "HTA_30KV":   ("HTA 30 kV (T07: 0,24m · RS01-08: 0m)",  (0.55, 0.05, 0.92), 0.19, -1.10),
    "ELEC_BT":    ("BT / Feeders TPC (T06: 0,00 m)",        (0.76, 0.22, 0.96), 0.15, -0.95),
    "TELECOM_FO": ("Telecom / Fibres (21 calques S2)",      (0.06, 0.78, 0.20), 0.12, -0.85),
    "BUSE":       ("Buses / Assainissement",                (0.48, 0.26, 0.12), 0.26, -1.80),
    "HT_220KV":   ("HT 60/220 kV GRTE (DT02: 2,00 m)",      (0.96, 0.04, 0.52), 0.13, +16.5),
}


# ------------------------------------------------------------------------------
# UTILITAIRES GÉOMÉTRIQUES & MATÉRIAUX (BLENDER 3.6 -> 5.0+)
# ------------------------------------------------------------------------------
def load_mnt():
    raw = zlib.decompress(base64.b64decode(MNT_Z_B64))
    vals = struct.unpack(f"<{NX * NY}H", raw)
    return [[vals[r * NX + c] / 1000.0 for c in range(NX)] for r in range(NY)]


def load_json_b64(b64_str):
    return json.loads(zlib.decompress(base64.b64decode(b64_str)).decode("utf-8"))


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


def z_encc_covadis(x_loc, y_loc):
    """Altitude exacte du tablier selon profil en long passerelle.dxf (Covadis 01/12/2026) + Rampe U."""
    if x_loc <= 12.0:
        if y_loc <= 37.94:
            return 27.46 + max(0.0, y_loc) * 0.02873
        return 28.55
    if y_loc <= 82.8:
        t = max(0.0, min(1.0, (x_loc - 12.0) / 54.0))
        return 28.55 - t * 3.15
    t = max(0.0, min(1.0, (66.0 - x_loc) / 44.0))
    return 25.10 - t * 2.65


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
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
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


def add_prism_from_quad(name, quad_xy, z_bot, z_top, mat, col):
    """Crée un massif de fondation 3D exactement orienté à partir des 4 sommets DXF."""
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    vb = [bm.verts.new((p[0], p[1], z_bot)) for p in quad_xy]
    vt = [bm.verts.new((p[0], p[1], z_top)) for p in quad_xy]
    bm.faces.new((vb[0], vb[3], vb[2], vb[1]))
    bm.faces.new((vt[0], vt[1], vt[2], vt[3]))
    for k in range(4):
        kn = (k + 1) % 4
        bm.faces.new((vb[k], vb[kn], vt[kn], vt[k]))
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(mat)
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


def add_curve(name, pts, rad, mat, col, res=3, closed=False):
    cu = bpy.data.curves.new(name=name, type='CURVE')
    cu.dimensions = '3D'; cu.bevel_depth = rad; cu.bevel_resolution = res; cu.fill_mode = 'FULL'
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        sp.points[i].co = (x, y, z, 1.0)
    sp.use_cyclic_u = closed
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
            f = bm.faces.new((vgrid[r][c], vgrid[r][c + 1], vgrid[r + 1][c + 1], vgrid[r + 1][c]))
            f.smooth = True
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(mat_mnt)
    if hasattr(obj, "visible_shadow") and ALPHA_TERRAIN < 0.99:
        obj.visible_shadow = False
    col.objects.link(obj)

def build_realistic_railway(grid, p_start, p_end, col, m_ballast, m_sleeper, m_steel_rail):
    """Construit une vraie voie ferrée 3D (ballast trapézoïdal + traverses 0,75 m + 2 rails 1,435 m)
    drapée au-dessus du MNT tous les 2 m pour être parfaitement visible en Viewport et au rendu F12."""
    x0, y0 = p_start
    x1, y1 = p_end
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L           # Vecteur unitaire longitudinal
    nx, ny = -uy, ux                  # Vecteur unitaire perpendiculaire (largeur voie)

    def z_track_base(px, py):
        # Toujours +0,12 m au-dessus du MNT local (jamais enterré!)
        return bz(sample_z(grid, px, py) + 0.12)

    # A. Lit de ballast trapézoïdal continu (largeur 4,0 m en pied, 2,9 m en crête, hauteur 0,40 m)
    n_seg = int(L / 2.0)
    bm_b = bmesh.new()
    rings = []
    for i in range(n_seg + 1):
        d = L * (i / n_seg)
        px, py = x0 + ux * d, y0 + uy * d
        zb = z_track_base(px, py)
        # 4 sommets trapèze : bas-G, bas-D, haut-D, haut-G
        v0 = bm_b.verts.new((px - nx * 2.05, py - ny * 2.05, zb - 0.30))
        v1 = bm_b.verts.new((px + nx * 2.05, py + ny * 2.05, zb - 0.30))
        v2 = bm_b.verts.new((px + nx * 1.45, py + ny * 1.45, zb + 0.28))
        v3 = bm_b.verts.new((px - nx * 1.45, py - ny * 1.45, zb + 0.28))
        rings.append((v0, v1, v2, v3))
    bm_b.faces.new((rings[0][0], rings[0][3], rings[0][2], rings[0][1]))
    bm_b.faces.new((rings[-1][0], rings[-1][1], rings[-1][2], rings[-1][3]))
    for i in range(n_seg):
        rA, rB = rings[i], rings[i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            bm_b.faces.new((rA[k], rA[kn], rB[kn], rB[k]))
    bm_b.normal_update()
    mesh_b = bpy.data.meshes.new("Chemin_de_Fer_CHF_Ballast")
    bm_b.to_mesh(mesh_b); bm_b.free()
    obj_b = bpy.data.objects.new("Chemin_de_Fer_CHF_Ballast", mesh_b)
    obj_b.data.materials.append(m_ballast)
    col.objects.link(obj_b)

    # B. Traverses (espacées tous les 0,75 m, 2,50 m × 0,24 m × 0,16 m) dans un seul mesh optimisé
    angle_z = math.atan2(dy, dx)
    rot_m = Matrix.Rotation(angle_z, 4, 'Z')
    bm_t = bmesh.new()
    n_slp = int(L / 0.75)
    for i in range(n_slp + 1):
        d = L * (i / n_slp)
        px, py = x0 + ux * d, y0 + uy * d
        zb = z_track_base(px, py)
        ret = bmesh.ops.create_cube(bm_t, size=1.0)
        bmesh.ops.scale(bm_t, vec=Vector((0.24, 2.50, 0.16)), verts=ret["verts"])
        bmesh.ops.transform(bm_t, matrix=Matrix.Translation((px, py, zb + 0.34)) @ rot_m, verts=ret["verts"])
    bm_t.normal_update()
    mesh_t = bpy.data.meshes.new("Chemin_de_Fer_CHF_Traverses")
    bm_t.to_mesh(mesh_t); bm_t.free()
    obj_t = bpy.data.objects.new("Chemin_de_Fer_CHF_Traverses", mesh_t)
    obj_t.data.materials.append(m_sleeper)
    col.objects.link(obj_t)

    # C. Deux vrais rails métalliques (écartement standard UIC 1,435 m -> ±0,7175 m)
    for side_name, sgn in (("Sud", -1.0), ("Nord", 1.0)):
        bm_r = bmesh.new()
        rrings = []
        off = sgn * 0.7175
        hw_r = 0.055  # Largeur champignon 11 cm (bien lisible en 3D)
        for i in range(n_seg + 1):
            d = L * (i / n_seg)
            px = x0 + ux * d + nx * off
            py = y0 + uy * d + ny * off
            zb = z_track_base(px, py)
            v0 = bm_r.verts.new((px - nx * hw_r, py - ny * hw_r, zb + 0.42))
            v1 = bm_r.verts.new((px + nx * hw_r, py + ny * hw_r, zb + 0.42))
            v2 = bm_r.verts.new((px + nx * hw_r, py + ny * hw_r, zb + 0.60))
            v3 = bm_r.verts.new((px - nx * hw_r, py - ny * hw_r, zb + 0.60))
            rrings.append((v0, v1, v2, v3))
        bm_r.faces.new((rrings[0][0], rrings[0][3], rrings[0][2], rrings[0][1]))
        bm_r.faces.new((rrings[-1][0], rrings[-1][1], rrings[-1][2], rrings[-1][3]))
        for i in range(n_seg):
            rA, rB = rrings[i], rrings[i + 1]
            for k in range(4):
                kn = (k + 1) % 4
                bm_r.faces.new((rA[k], rA[kn], rB[kn], rB[k]))
        bm_r.normal_update()
        mesh_r = bpy.data.meshes.new(f"Chemin_de_Fer_CHF_Rail_{side_name}")
        bm_r.to_mesh(mesh_r); bm_r.free()
        obj_r = bpy.data.objects.new(f"Chemin_de_Fer_CHF_Rail_{side_name}", mesh_r)
        obj_r.data.materials.append(m_steel_rail)
        col.objects.link(obj_r)


def build_truss(name, p1, p2, w, h, nb, m_st, m_dk, m_org, col, with_roof=False):
    ps, pe = Vector(p1), Vector(p2)
    ax = pe - ps; u = ax.normalized()
    sd = Vector((-u.y, u.x, 0)).normalized(); up = Vector((0, 0, 1))
    hw = w * 0.5; th = 0.65
    mesh = bpy.data.meshes.new(f"{name}_Tablier")
    obj = bpy.data.objects.new(f"{name}_Tablier", mesh)
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in (ps - sd*hw - up*th, ps + sd*hw - up*th, ps + sd*hw, ps - sd*hw)]
    ve = [bm.verts.new(c) for c in (pe - sd*hw - up*th, pe + sd*hw - up*th, pe + sd*hw, pe - sd*hw)]
    bm.faces.new((vs[0], vs[3], vs[2], vs[1])); bm.faces.new((ve[0], ve[1], ve[2], ve[3]))
    for k in range(4):
        kn = (k + 1) % 4; bm.faces.new((vs[k], vs[kn], ve[kn], ve[k]))
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(m_dk); col.objects.link(obj)

    tm = bpy.data.meshes.new(f"{name}_Treillis")
    to = bpy.data.objects.new(f"{name}_Treillis", tm)
    bmt = bmesh.new()
    def strut(a, b, r=0.065):
        d = b - a
        if d.length < 1e-4: return
        ret = bmesh.ops.create_cone(bmt, cap_ends=True, segments=6, radius1=r, radius2=r, depth=d.length)
        rm = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.transform(bmt, matrix=Matrix.Translation((a + b) * 0.5) @ rm, verts=ret["verts"])
    for sgn in (-1.0, 1.0):
        off = sd * (hw * sgn)
        pb = [ps + ax * (i / nb) + off for i in range(nb + 1)]
        pt = [ps + ax * (i / nb) + off + up * h for i in range(nb + 1)]
        strut(pb[0], pb[-1], 0.095); strut(pt[0], pt[-1], 0.095)
        for i in range(nb + 1):
            strut(pb[i], pt[i], 0.06)
            if i < nb:
                strut(pb[i], pt[i + 1] if i % 2 == 0 else pb[i + 1], 0.055)
    bmt.normal_update(); bmt.to_mesh(tm); bmt.free()
    to.data.materials.append(m_st); col.objects.link(to)

    if with_roof:
        rm = bpy.data.meshes.new(f"{name}_Auvent")
        ro = bpy.data.objects.new(f"{name}_Auvent", rm)
        bmr = bmesh.new()
        hr = hw + 0.35; zr = up * (h + 0.35); rt = up * 0.22
        r0 = [bmr.verts.new(c) for c in (ps - sd*hr + zr, ps + sd*hr + zr, ps + sd*hr + zr + rt, ps - sd*hr + zr + rt)]
        r1 = [bmr.verts.new(c) for c in (pe - sd*hr + zr, pe + sd*hr + zr, pe + sd*hr + zr + rt, pe - sd*hr + zr + rt)]
        bmr.faces.new((r0[0], r0[3], r0[2], r0[1])); bmr.faces.new((r1[0], r1[1], r1[2], r1[3]))
        for k in range(4):
            kn = (k + 1) % 4; bmr.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
        bmr.normal_update(); bmr.to_mesh(rm); bmr.free()
        ro.data.materials.append(m_org); col.objects.link(ro)


def build_hud(cam, col):
    cam.data.clip_start = min(cam.data.clip_start, 0.2)
    d = 2.50
    ren = bpy.context.scene.render
    asp = float(ren.resolution_x) / max(1.0, float(ren.resolution_y))
    vw = d * (cam.data.sensor_width / max(10.0, cam.data.lens))
    vh = vw / asp
    cw = vw * 0.315; rh = cw * 0.080
    items = [
        ("CUT",   "ROUGE (11/26) : Coupure directe reseau 0,00 m",  (0.95, 0.08, 0.08)),
        ("TRCH",  "ORANGE (6/26) : Dans la fouille <= 1,00 m",      (0.96, 0.45, 0.04)),
        ("ROAD",  "MAGENTA (1/26): T05 EN PLEINE CHAUSSEE 2x2 !",   (0.92, 0.05, 0.62)),
        ("SERV",  "JAUNE (6/26)  : Servitude 42\" / Rail / HT",     (0.96, 0.80, 0.08)),
        ("OK",    "VERT (2/26)   : Libre (> 2,5 m, T04 pres rail)", (0.12, 0.72, 0.30)),
        ("HY42",  "2 x 42\" Brut + GZ3 & Gaz RGG3 (T08: 0,62 m)",   (0.88, 0.14, 0.04)),
        ("EAU",   "Eau D900 Fergoug (RN06-07: 0m) + 30\" + 2x20\"", (0.00, 0.48, 0.95)),
        ("HTA",   "HTA 30 kV (T07: 0,24m · RS01-08: 0m) & BT TPC",  (0.58, 0.08, 0.92)),
        ("FO",    "Telecom / Fibres (21 calques S2) & HT GRTE",     (0.06, 0.78, 0.20)),
    ]
    hh = rh * 1.95; fh = rh * 1.35; ch = hh + len(items) * rh + fh + rh * 0.45
    cx = 0.5 * vw - vw * 0.02 - 0.5 * cw
    cy = 0.5 * vh - vh * 0.03 - 0.5 * ch

    root = bpy.data.objects.new("HUD_Legende_Audit_ENCC_01-12-2026", None)
    root.parent = cam; root.location = Vector((cx, cy, -d))
    col.objects.link(root)

    m_bg = make_shadeless("Mat_HUD_Bg", (0.04, 0.02, 0.02), 0.90, 0.9)
    m_bd = make_shadeless("Mat_HUD_Bd", (0.85, 0.10, 0.10), 1.0,  1.15)
    m_hd = make_shadeless("Mat_HUD_Hd", (0.50, 0.06, 0.06), 0.96, 1.0)
    m_wh = make_shadeless("Mat_HUD_Wh", (0.98, 0.97, 0.96), 1.0,  1.2)
    m_am = make_shadeless("Mat_HUD_Am", (1.00, 0.82, 0.48), 1.0,  1.15)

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

    txt("HUD_T1", "AUDIT ENCC 01/12/2026 — 26 SEMELLES", 0, ty - hh * 0.32, rh * 0.50, m_wh, 'CENTER')
    txt("HUD_T2", "REJET REJ-01 · 11 coupures 0m · T05 sur 2x2 · H~4,8m", 0, ty - hh * 0.74, rh * 0.35, m_am, 'CENTER')

    yc = ty - hh - rh * 0.65
    for k, lbl, rgb in items:
        msw = make_shadeless(f"Mat_HUD_Sw_{k}", rgb, 1.0, 1.45)
        add_box(f"HUD_Sw_{k}", (-0.5 * cw + cw * 0.08, yc, 0.002), (cw * 0.09, rh * 0.44, 0.002), msw, col, parent=root, no_shadow=True)
        txt(f"HUD_Lb_{k}", lbl, -0.5 * cw + cw * 0.15, yc, rh * 0.39, m_wh, 'LEFT')
        yc -= rh

    txt("HUD_Ft", "Regle site : 0 reseau deplacable · Z non certifie (33 a Z=0) · PA-1 actif", 0, -0.5 * ch + fh * 0.5, rh * 0.30, m_am, 'CENTER')


# ------------------------------------------------------------------------------
# EXÉCUTION PRINCIPALE
# ------------------------------------------------------------------------------
def main():
    if CLEAR_SCENE:
        clear_scene()

    grid = load_mnt()
    nets_data = load_json_b64(NETS_RIZ_B64)
    footings_data = load_json_b64(FOOTINGS_B64)
    columns_data  = load_json_b64(COLUMNS_B64)

    c_mnt    = make_col("01_MNT_Topo_RIZ_262pts")
    c_site   = make_col("02_Voirie_2x2_Rail_CHF_et_S2")
    c_nets   = make_col("03_Reseaux_RIZ_48_Calques")
    c_found  = make_col("04_Semelles_ENCC_01-12_26_Appuis")
    c_bridge = make_col("05_Poteaux_HEA_et_Passerelle_ENCC")
    c_hse    = make_col("06_Zones_Conflits_et_Gabarit_14m")
    c_cam    = make_col("07_Legende_HUD_et_Cameras")

    m_mnt   = make_mat("Mat_MNT_RIZ",          (0.66, 0.58, 0.46), 0.90, 0.0, ALPHA_TERRAIN)
    m_road  = make_mat("Mat_Chaussee_2x2",     (0.14, 0.15, 0.17), 0.85, 0.0, 0.70)
    m_tpc   = make_mat("Mat_TPC_2x2",          (0.46, 0.48, 0.50), 0.85, 0.0, 0.68)
    m_ballast = make_mat("Mat_Ballast_CHF",     (0.28, 0.26, 0.24), 0.95, 0.0)
    m_sleeper = make_mat("Mat_Traverses_CHF",   (0.22, 0.14, 0.09), 0.85, 0.0)
    m_rail_st = make_mat("Mat_Rails_Acier_CHF", (0.78, 0.80, 0.84), 0.25, 0.95, 1.0, 0.15)
    m_s2    = make_mat("Mat_Poste_S2",         (0.86, 0.80, 0.68), 0.75)
    m_conc  = make_mat("Mat_Beton_S2",         (0.64, 0.62, 0.59), 0.80)
    m_st    = make_mat("Mat_Acier_ENCC",       (0.42, 0.46, 0.50), 0.36, 0.82)
    m_col   = make_mat("Mat_Poteaux_HEA160",   (0.15, 0.18, 0.22), 0.35, 0.85)
    m_dk    = make_mat("Mat_Tablier_ENCC",     (0.26, 0.28, 0.31), 0.72)
    m_org   = make_mat("Mat_Orange_SONATRACH", (0.93, 0.42, 0.05), 0.35, 0.15)
    m_glass = make_mat("Mat_Ascenseur_DXF",    (0.20, 0.62, 0.85), 0.10, 0.15, 0.45)
    m_g14   = make_mat("Mat_Convoi_14m_Choc",  (0.95, 0.08, 0.06), 0.20, 0.0, 0.24)
    m_inox  = make_mat("Mat_Chaudiere_GNL",    (0.76, 0.78, 0.80), 0.22, 0.92)

    status_mats = {
        "CUT_0M":     make_mat("Mat_Semelle_Coupure_0m",    (0.92, 0.04, 0.04), 0.35, 0.0, 1.0, 0.75),
        "TRENCH_1M":  make_mat("Mat_Semelle_Fouille_1m",    (0.96, 0.44, 0.02), 0.35, 0.0, 1.0, 0.45),
        "ROAD_BLOCK": make_mat("Mat_Semelle_Chaussee_T05",  (0.92, 0.04, 0.60), 0.35, 0.0, 1.0, 0.75),
        "SERVITUDE":  make_mat("Mat_Semelle_Servitude",     (0.95, 0.78, 0.06), 0.40, 0.0, 1.0, 0.30),
        "CLEAR":      make_mat("Mat_Semelle_Libre",         (0.10, 0.65, 0.24), 0.40, 0.0, 1.0, 0.25),
    }
    m_alert_ring = make_mat("Mat_Anneau_Collision", (1.00, 0.05, 0.05), 0.25, 0.0, 0.90, 2.2)

    # 1. MNT réel 262 points ALT
    build_mnt(grid, c_mnt, m_mnt)

    # 2. Highway 2x2 (s=38..59 m), Voie ferrée CHF, Poste S2 & Fosses
    z_hw = sample_z(grid, 5.3, 45.0)
    add_box("Highway_2x2_SO", (35.0, 44.2, bz(z_hw) + 0.06), (170.0, 12.66, 0.14), m_road, c_site, no_shadow=True)
    add_box("Highway_TPC",    (35.0, 51.6, bz(z_hw) + 0.09), (170.0,  2.14, 0.16), m_tpc,  c_site, no_shadow=True)
    add_box("Highway_2x2_NE", (35.0, 56.8, bz(z_hw) + 0.08), (170.0,  8.31, 0.14), m_road, c_site, no_shadow=True)
    build_realistic_railway(grid, RAIL_LINE[0], RAIL_LINE[1], c_site, m_ballast, m_sleeper, m_rail_st)

    add_box("Poste_Controle_S2_Socle", (-0.8, -5.0, bz(26.2)), (20.0, 9.0, 2.8), m_conc, c_site)
    add_box("Poste_Controle_S2_Bati",  (-0.8, -5.0, bz(29.8)), (17.5, 7.6, 4.6), m_s2,   c_site)
    add_box("Fosses_S2",               (13.5,  1.5, bz(24.5)), ( 6.5, 5.0, 1.5), m_conc, c_site)

    # 3. Les 48 calques réseaux réels du corridor S2 (émissifs prêts F12)
    cat_mats = {k: make_mat(f"Mat_RIZ_{k}", rgb, 0.28, 0.15, 1.0, EMISSION_RESEAUX) for k, (_, rgb, _, _) in NET_STYLES.items()}
    for idx_n, net in enumerate(nets_data):
        cat = net["cat"]
        _, _, rad, dz = NET_STYLES[cat]
        mat_n = cat_mats[cat]
        safe_nm = "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in net["name"])[:42]
        for s_i, seg in enumerate(net["segs"]):
            pts3 = [(px, py, bz(sample_z(grid, px, py) + dz)) for px, py in seg]
            add_curve(f"RIZ_{idx_n:02d}_{safe_nm}_{s_i}", pts3, rad, mat_n, c_nets, res=3)

    # 4. LES 26 SEMELLES EXACTES DU DXF ENCC DU 01/12/2026 (position, angle & dimensions 1:1!)
    for f in footings_data:
        cx, cy = f["ctr"]
        zg = sample_z(grid, cx, cy)
        mf = status_mats[f["status"]]
        add_prism_from_quad(f"Semelle_{f['id']}_{f['status']}", f["quad"], bz(zg - 1.85), bz(zg - 0.95), mf, c_found)
        pts_shrunk = [[cx + (p[0] - cx) * 0.35, cy + (p[1] - cy) * 0.35] for p in f["quad"]]
        add_prism_from_quad(f"Fut_{f['id']}", pts_shrunk, bz(zg - 0.95), bz(zg + 0.15), mf, c_found)

        if AFFICHER_MARQUEURS_CHOC and f["status"] in ("CUT_0M", "ROAD_BLOCK"):
            ring_pts = [
                (cx + 1.8 * math.cos(k / 24.0 * 2.0 * math.pi),
                 cy + 1.8 * math.sin(k / 24.0 * 2.0 * math.pi),
                 bz(zg) + 0.25)
                for k in range(24)
            ]
            add_curve(f"Alerte_Choc_{f['id']}", ring_pts, 0.12, m_alert_ring, c_hse, res=3, closed=True)

    # 5. TOUS LES POTEAUX HEA160 DU DXF + SUPERSTRUCTURE SELON PROFIL COVADIS (01/12/2026)
    for idx_c, (px, py) in enumerate(columns_data, 1):
        zg = sample_z(grid, px, py)
        zt = z_encc_covadis(px, py) - 0.55
        if zt > zg + 0.3:
            add_beam(f"Poteau_HEA160_{idx_c:02d}", Vector((px, py, bz(zg - 0.95))), Vector((px, py, bz(zt))), 0.22, m_col, c_bridge, sides=8)

    build_truss("01_Travee_Montante_2p88", (5.3, 1.5, bz(27.46)), (5.3, 37.94, bz(28.55)), 4.0, 2.5, 16, m_st, m_dk, m_org, c_bridge, with_roof=True)
    build_truss("02_Travee_Palier_28m55",  (5.3, 37.94, bz(28.55)), (5.3, 82.86, bz(28.55)), 4.2, 2.6, 20, m_st, m_dk, m_org, c_bridge, with_roof=True)

    build_truss("03_RampeU_Sud_RS01_RS08",   (7.2, 80.5, bz(28.55)), (66.1, 79.0, bz(25.40)), 3.6, 2.1, 24, m_st, m_dk, m_org, c_bridge, with_roof=False)
    build_truss("04_RampeU_DemiTour_Est",    (66.1, 79.0, bz(25.40)), (66.2, 85.8, bz(25.10)), 3.6, 2.1, 4,  m_st, m_dk, m_org, c_bridge, with_roof=False)
    build_truss("05_RampeU_Nord_RN01_RN07",  (66.2, 85.8, bz(25.10)), (20.5, 86.4, bz(22.45)), 3.6, 2.1, 18, m_st, m_dk, m_org, c_bridge, with_roof=False)

    z_asc = sample_z(grid, 11.5, 84.5)
    add_box("Bloc_Ascenseur_DXF_Contradiction", (11.5, 84.5, bz(z_asc + 4.0)), (3.0, 2.2, 8.0), m_glass, c_bridge, no_shadow=True)

    # 6. GABARIT CONVOI 14,00 m (CHOC VERTICAL SUR TABLIER À +28,55 m)
    if AFFICHER_CONVOI_14M:
        add_box("Gabarit_Convoi_14m_Choc", (5.3, 44.2, bz(z_hw + 7.0)), (14.0, 7.5, 14.0), m_g14, c_hse, no_shadow=True)
        add_beam("Chaudiere_GNL_Arzew", Vector((-22.0, 44.2, bz(z_hw + 3.8))), Vector((-7.0, 44.2, bz(z_hw + 3.8))), 2.3, m_inox, c_hse, sides=20)

    # 7. ÉCLAIRAGE, 4 CAMÉRAS D'AUDIT & LÉGENDE 3D HUD FIXE
    sd = bpy.data.lights.new("Soleil_Arzew", type='SUN'); sd.energy = 4.2
    so = bpy.data.objects.new("Soleil_Arzew", sd); so.rotation_euler = (math.radians(45), math.radians(15), math.radians(-36))
    c_cam.objects.link(so)

    def add_cam(nm, loc, tgt, lens=28.0):
        cd = bpy.data.cameras.new(nm); cd.lens = lens; cd.clip_start = 0.2; cd.clip_end = 2500.0
        co = bpy.data.objects.new(nm, cd); co.location = Vector(loc)
        co.rotation_euler = (Vector(tgt) - co.location).to_track_quat('-Z', 'Y').to_euler()
        c_cam.objects.link(co)
        return co

    cam1 = add_cam("Cam_01_Globale_26_Semelles_ENCC",  (96.0, -34.0, bz(72.0)),  (24.0, 58.0, bz(23.5)), 28.0)
    add_cam("Cam_02_Zoom_Collisions_RampeU_D900_UDE",  (94.0,  58.0, bz(44.0)),  (38.0, 82.0, bz(22.5)), 32.0)
    add_cam("Cam_03_Zoom_T05_Chaussee_T06_TPC_T07",    (-30.0, 44.0, bz(36.0)),  ( 6.0, 54.0, bz(24.5)), 30.0)
    add_cam("Cam_04_Plan_Orthographique_26_Semelles",  (24.0,  50.0, bz(215.0)), (24.0, 50.0, bz(22.5)), 35.0)
    add_cam("Cam_05_Zoom_Chemin_de_Fer_CHF_T03_T04",   (-28.0, 18.0, bz(34.0)),  ( 6.0, 28.0, bz(23.5)), 32.0)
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

    print("=" * 82)
    print(f"MAQUETTE 3D VERSION FINALE ENCC (01/12/2026) GÉNÉRÉE : {len(footings_data)} SEMELLES & {len(nets_data)} RÉSEAUX !")
    print("  • 11 semelles ROUGES (coupure 0,00 m) · 6 ORANGES (fouille <= 1 m) · T05 MAGENTA (sur 2x2)")
    print("  -> Appuyez sur F12 (Render Image) ou changez de caméra (Cam_01 à Cam_04).")
    print("=" * 82)


if __name__ == "__main__":
    main()
