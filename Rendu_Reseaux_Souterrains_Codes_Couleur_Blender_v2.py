# ==============================================================================
# SCRIPT BLENDER 3.6 / 4.x / 5.0+ — RENDU RÉSEAUX SOUTERRAINS (V2)
# CODES COULEUR + LÉGENDE 3D FIXE FACE CAMÉRA (HUD) + COUPES DE TRANCHÉES (F12)
# ==============================================================================
# SONATRACH — Activité Liquéfaction & Séparation / DRI Arzew (Poste Contrôle S2)
#
# NOUVEAUTÉS VERSION V2 :
#   1. LÉGENDE 3D FIXE FACE CAMÉRA (Collection "13_Legende_HUD_Camera_Rendu") :
#      - Parentée automatiquement à la caméra active : suit tous vos mouvements
#        et reste parfaitement cadrée au rendu final (F12) quelle que soit la focale.
#      - Cartouche SONATRACH + pastilles couleur émissives + noms exacts des 9 réseaux.
#   2. COUPES DE TRANCHÉES 3D VISIBLES AU RENDU (Collection "14_Coupe_Tranchee_Rendu") :
#      - Découpe booléenne non destructive (Boolean DIFFERENCE) dans le terrain/MNT
#        sur 2 secteurs critiques :
#          * Tranchée T1 (Rive NE / Rampe U — P9 / Gaz RGG3 à 4 cm + UDE + HTA 30 kV)
#          * Tranchée T2 (Talus Sud — P1/P2 / Conduite Hydrocarbures 42" Brut)
#      - Parois de coupe géologique (terre végétale, remblai, lit de pose sable),
#        blindage métallique, balisage périphérique orange et cotes 3D lisibles.
#      - Détection automatique du repère de votre scène (MNT réel -22,95° OU repère DXF 0°).
#   3. RENDU RÉSEAUX SOUTERRAINS (EEVEE / Cycles, Blender 3.6 à 5.0+) :
#      - Transparence paramétrable du sol/chaussées + réseaux émissifs + marquage sol.
#
# MODE D'EMPLOI :
#   1. Ouvrir votre scène Blender (Maquette_Complete_MNT, Passerelle_S2 ou .blend).
#   2. Onglet "Scripting" -> "Open" -> sélectionner ce fichier .py.
#   3. Ajuster si besoin les options ci-dessous (CODE_COULEUR, ALPHA_TERRAIN, etc.).
#   4. Cliquer sur "Run Script" (Alt + P) -> puis appuyer sur F12 (Render Image) !
# ==============================================================================

import bpy
import bmesh
import math
from mathutils import Vector, Matrix

# ------------------------------------------------------------------------------
# PARAMÈTRES UTILISATEUR
# ------------------------------------------------------------------------------
CODE_COULEUR       = "SONATRACH_DXF"  # "SONATRACH_DXF" (Annexe 1) ou "NF_P_98_332" (Norme VRD)
ALPHA_TERRAIN      = 0.58             # Transparence du sol (1.0 = sol opaque hors tranchées ; 0.45-0.60 = X-Ray)
ALPHA_CHAUSSEE     = 0.72             # Transparence des chaussées 2x2 au rendu
EMISSION_RESEAUX   = 1.9              # Intensité lumineuse des réseaux (1.5 à 3.0)
RAYON_MIN_RENDU    = 0.16             # Rayon minimal (m) pour les câbles fins en F12

CREER_MARQUAGE_SOL = True             # Rubans de marquage-piquetage colorés en surface (+0,16 m)
CREER_LEGENDE_HUD  = True             # Légende 3D fixe parentée à la caméra active
POSITION_LEGENDE   = "HAUT_DROITE"    # "HAUT_DROITE", "BAS_DROITE" ou "HAUT_GAUCHE"
ECHELLE_LEGENDE    = 1.0              # Multiplicateur de taille de la légende (0.8 à 1.3)

CREER_COUPES_TRANCHEES = True         # Découpe booléenne de 2 tranchées ouvertes (RGG3/30kV + 42" Brut)
ACTIVER_CAM_TRANCHEE   = False        # Mettre True pour basculer automatiquement sur la caméra gros plan tranchée

# ------------------------------------------------------------------------------
# TABLES DES CODES COULEUR (RVB linéaire Blender 0.0 -> 1.0)
# ------------------------------------------------------------------------------
PALETTES = {
    "SONATRACH_DXF": {
        "42_BRUT":  ("Hydrocarbures 42\" Brut",     (0.85, 0.03, 0.03), 0.55),
        "GAZ_RGG3": ("Gaz RGG3 (P9 a 4 cm)",        (1.00, 0.42, 0.00), 0.34),
        "UDE_RIZ":  ("Double Eau indus. UDE RIZ",   (0.00, 0.45, 0.95), 0.28),
        "EAU_DRE":  ("Conduite Eau EAU-DRE",        (0.00, 0.72, 0.85), 0.22),
        "HTA_30KV": ("Cables HTA 30 kV",            (0.55, 0.05, 0.90), 0.20),
        "BT_TPC":   ("Cables BT (TPC - P5)",        (0.75, 0.15, 0.95), 0.18),
        "FIBRE":    ("Fibre Optique active",        (0.05, 0.78, 0.18), 0.16),
        "BUSE":     ("Buses / Assainissement",      (0.45, 0.26, 0.12), 0.28),
        "HT_220KV": ("Ligne aerienne HT 60/220kV",  (0.95, 0.02, 0.52), 0.14),
    },
    "NF_P_98_332": {
        "42_BRUT":  ("Hydrocarbures 42\" (Jaune)",  (1.00, 0.82, 0.00), 0.55),
        "GAZ_RGG3": ("Gaz RGG3 (Jaune)",            (1.00, 0.70, 0.00), 0.34),
        "UDE_RIZ":  ("Eau UDE RIZ (Bleu)",          (0.00, 0.42, 0.95), 0.28),
        "EAU_DRE":  ("Eau EAU-DRE (Bleu)",          (0.05, 0.58, 0.98), 0.22),
        "HTA_30KV": ("Electricite 30 kV (Rouge)",   (0.95, 0.04, 0.04), 0.20),
        "BT_TPC":   ("Electricite BT (Rouge)",      (1.00, 0.12, 0.08), 0.18),
        "FIBRE":    ("Telecoms / Fibre (Vert)",     (0.05, 0.80, 0.18), 0.16),
        "BUSE":     ("Assainissement (Marron)",     (0.45, 0.25, 0.10), 0.28),
        "HT_220KV": ("HT 60/220 kV (Rouge)",        (0.95, 0.02, 0.22), 0.14),
    },
}


# ------------------------------------------------------------------------------
# UTILITAIRES GÉNÉRAUX (COLLECTIONS, MATÉRIAUX, REPÈRE SCÈNE, RAYCAST)
# ------------------------------------------------------------------------------
def reset_collection(name):
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        return old
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def set_blend_mode(mat, is_transparent):
    if hasattr(mat, "surface_render_method"):  # Blender 4.2+ / 5.0
        mat.surface_render_method = 'BLENDED' if is_transparent else 'DITHERED'
    elif hasattr(mat, "blend_method"):         # Blender 3.6 / 4.0 / 4.1
        mat.blend_method = 'BLEND' if is_transparent else 'OPAQUE'
        if hasattr(mat, "shadow_method"):
            mat.shadow_method = 'NONE' if is_transparent else 'OPAQUE'


def make_shadeless_mat(name, rgb, alpha=1.0, emission_strength=1.0):
    """Matériau auto-éclairé (HUD, textes, pastilles) indépendant des ombres et du soleil."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (420, 0)
    em  = nt.nodes.new("ShaderNodeEmission");       em.location  = (0, 60)
    em.inputs["Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    em.inputs["Strength"].default_value = emission_strength
    if alpha < 0.999:
        tr  = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.location  = (0, -80)
        mix = nt.nodes.new("ShaderNodeMixShader");       mix.location = (220, 0)
        mix.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
        nt.links.new(em.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        set_blend_mode(mat, True)
    else:
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        set_blend_mode(mat, False)
    mat.diffuse_color = (rgb[0], rgb[1], rgb[2], alpha)
    return mat


def make_pbr_mat(name, rgb, roughness=0.55, metallic=0.0, alpha=1.0, emission=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("Principled BSDF")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    if "Roughness" in bsdf.inputs: bsdf.inputs["Roughness"].default_value = roughness
    if "Metallic" in bsdf.inputs:  bsdf.inputs["Metallic"].default_value = metallic
    if "Alpha" in bsdf.inputs:     bsdf.inputs["Alpha"].default_value = alpha
    if emission > 0.0:
        ek = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
        if ek in bsdf.inputs: bsdf.inputs[ek].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
        if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = emission
    set_blend_mode(mat, alpha < 0.999)
    mat.diffuse_color = (rgb[0], rgb[1], rgb[2], alpha)
    return mat


def make_ground_xray_renderable(obj, alpha_val):
    if not obj or obj.type != 'MESH' or not obj.data.materials:
        return False
    if hasattr(obj, "visible_shadow") and alpha_val < 0.99:
        obj.visible_shadow = False
    for mat in obj.data.materials:
        if mat is None:
            continue
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf and "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha_val
        set_blend_mode(mat, alpha_val < 0.99)
        mat.diffuse_color = (mat.diffuse_color[0], mat.diffuse_color[1], mat.diffuse_color[2], alpha_val)
    return True


def detect_scene_frame():
    """Détecte si la scène utilise le MNT réel incliné (-22,95°) ou le repère DXF droit (0°)."""
    if bpy.data.objects.get("MNT_Reel_Grille_2m5") is not None:
        return "MNT_ALIGNED"
    return "DXF_STRAIGHT"


def dxf_xy_to_scene_xy(xd, yd, frame_mode):
    """Convertit une position DXF (xd, yd) vers les coordonnées XY de la scène ouverte."""
    if frame_mode == "MNT_ALIGNED":
        th = math.radians(-22.95)
        ct, st = math.cos(th), math.sin(th)
        dx = xd - 81.50
        dy = yd - 74.73
        return (100.0 + dx * ct - dy * st, 58.80 + dx * st + dy * ct), -22.95
    else:
        return (xd - 81.50, yd - 67.50), 0.0


def find_ground_meshes():
    grounds, roads = [], []
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        u = o.name.upper()
        if any(k in u for k in ("MNT_REEL", "TERRAIN_NATUREL")):
            grounds.append(o)
        elif any(k in u for k in ("CHAUSSEE_2X2", "HIGHWAY_2X2_CHAUSSEE", "TERRE_PLEIN_CENTRAL", "BALLAST")):
            roads.append(o)
    return grounds, roads


def raycast_surface_z(x, y, surfaces, fallback_z):
    best_z = None
    origin = Vector((x, y, 250.0))
    direction = Vector((0.0, 0.0, -1.0))
    for surf in surfaces:
        inv_m = surf.matrix_world.inverted()
        hit, loc, _, _ = surf.ray_cast(inv_m @ origin, (inv_m.to_3x3() @ direction).normalized())
        if hit:
            w_loc = surf.matrix_world @ loc
            if best_z is None or w_loc.z > best_z:
                best_z = w_loc.z
    return best_z if best_z is not None else fallback_z


def create_box_obj(name, center_xyz, size_xyz, mat, col, rot_z_deg=0.0, parent=None, no_shadow=False):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size_xyz), verts=bm.verts)
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.location = Vector(center_xyz)
    obj.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    if no_shadow and hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False
    col.objects.link(obj)
    return obj


# ------------------------------------------------------------------------------
# PARTIE 1 : RÉSEAUX SOUTERRAINS ÉMISSIFS + MARQUAGE AU SOL
# ------------------------------------------------------------------------------
def classify_network(obj_name):
    u = obj_name.upper()
    if any(k in u for k in ("42", "BRUT", "HY-")):                     return "42_BRUT"
    if any(k in u for k in ("RGG3", "GAZ", "PROJET")):                 return "GAZ_RGG3"
    if any(k in u for k in ("60_220", "60_202", "220KV", "HT_GRTE", "HT_60", "AERIENNE_HT")): return "HT_220KV"
    if any(k in u for k in ("UDE", "EAU_-", "EAU_INDUSTRIELLE")):      return "UDE_RIZ"
    if "DRE" in u or "EAU" in u:                                       return "EAU_DRE"
    if any(k in u for k in ("30KV", "30_KV", "HTA")):                  return "HTA_30KV"
    if any(k in u for k in ("BT", "CABLES", "TPC")):                   return "BT_TPC"
    if any(k in u for k in ("FIBRE", "FO_", "OPTIQUE")):               return "FIBRE"
    if any(k in u for k in ("BUSE", "ASSAIN")):                        return "BUSE"
    return None


def create_surface_marking_copy(src_obj, mat_mark, surfaces, target_col):
    if src_obj.type != 'CURVE':
        return None
    cu_new = bpy.data.curves.new(name=f"MarquageSol_{src_obj.name}", type='CURVE')
    cu_new.dimensions = '3D'
    cu_new.bevel_depth = max(0.14, min(0.26, src_obj.data.bevel_depth * 0.65))
    cu_new.bevel_resolution = 2
    cu_new.fill_mode = 'FULL'

    M = src_obj.matrix_world
    has_pts = False
    for sp in src_obj.data.splines:
        pts_w = [M @ bp.co for bp in sp.bezier_points] if sp.type == 'BEZIER' else [
            M @ Vector((p.co.x, p.co.y, p.co.z)) for p in sp.points
        ]
        if len(pts_w) < 2:
            continue
        sampled = []
        for i in range(len(pts_w) - 1):
            pA, pB = pts_w[i], pts_w[i + 1]
            n_sub = max(1, int((pB - pA).length / 6.0))
            for s in range(n_sub):
                p = pA.lerp(pB, s / float(n_sub))
                sampled.append((p.x, p.y, raycast_surface_z(p.x, p.y, surfaces, p.z + 1.5) + 0.16))
        pe = pts_w[-1]
        sampled.append((pe.x, pe.y, raycast_surface_z(pe.x, pe.y, surfaces, pe.z + 1.5) + 0.16))

        sp_new = cu_new.splines.new('POLY')
        sp_new.points.add(len(sampled) - 1)
        for idx, (x, y, z) in enumerate(sampled):
            sp_new.points[idx].co = (x, y, z, 1.0)
        has_pts = True

    if not has_pts:
        bpy.data.curves.remove(cu_new)
        return None
    ob_new = bpy.data.objects.new(f"MarquageSol_{src_obj.name}", cu_new)
    ob_new.data.materials.append(mat_mark)
    if hasattr(ob_new, "visible_shadow"):
        ob_new.visible_shadow = False
    target_col.objects.link(ob_new)
    return ob_new


def configure_underground_networks(palette, grounds, roads):
    all_surfaces = grounds + roads
    for g in grounds:
        make_ground_xray_renderable(g, ALPHA_TERRAIN)
    for r in roads:
        make_ground_xray_renderable(r, ALPHA_CHAUSSEE)

    scene = bpy.context.scene
    if hasattr(scene, "cycles"):
        scene.cycles.transparent_max_bounces = max(12, scene.cycles.transparent_max_bounces)
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "use_bloom"):
        scene.eevee.use_bloom = True

    col_mark = reset_collection("12_Marquage_Sol_Reseaux_Rendu")
    mat_cache, mat_mark_cache = {}, {}
    n_nets, n_marks = 0, 0

    for obj in list(bpy.data.objects):
        if obj.name.startswith("MarquageSol_") or obj.type != 'CURVE':
            continue
        net_key = classify_network(obj.name)
        if net_key is None:
            continue

        _, rgb, default_rad = palette[net_key]
        if net_key not in mat_cache:
            mat_cache[net_key]      = make_pbr_mat(f"Mat_Rendu_{CODE_COULEUR}_{net_key}", rgb, 0.28, 0.15, 1.0, EMISSION_RESEAUX)
            mat_mark_cache[net_key] = make_shadeless_mat(f"Mat_MarquageSol_{CODE_COULEUR}_{net_key}", rgb, 1.0, EMISSION_RESEAUX * 1.1)

        obj.hide_render = False
        obj.hide_viewport = False
        cu = obj.data
        cu.dimensions = '3D'
        cu.fill_mode = 'FULL'
        cu.bevel_depth = max(cu.bevel_depth, max(RAYON_MIN_RENDU, default_rad))
        cu.bevel_resolution = max(4, cu.bevel_resolution)
        cu.materials.clear()
        cu.materials.append(mat_cache[net_key])
        n_nets += 1

        if CREER_MARQUAGE_SOL and net_key != "HT_220KV" and all_surfaces:
            if create_surface_marking_copy(obj, mat_mark_cache[net_key], all_surfaces, col_mark):
                n_marks += 1

    for col in bpy.data.collections:
        if any(k in col.name.upper() for k in ("RESEAU", "MARQUAGE")):
            col.hide_render = False
            col.hide_viewport = False

    return n_nets, n_marks


# ------------------------------------------------------------------------------
# PARTIE 2 : LÉGENDE 3D FIXE FACE CAMÉRA (HUD AUTO-CADRÉ VISIBLE EN F12)
# ------------------------------------------------------------------------------
def build_camera_hud_legend(palette):
    scene = bpy.context.scene
    cam = scene.camera
    if cam is None:
        print("[AVERTISSEMENT] Aucune caméra active : légende HUD ignorée.")
        return

    # Garantir que clip_start n'écrase pas le HUD placé à Z = -2.5 m devant la caméra
    cam.data.clip_start = min(cam.data.clip_start, 0.2)

    col_hud = reset_collection("13_Legende_HUD_Camera_Rendu")

    # Calcul exact du champ de vision (frustum) à distance d = 2,5 m devant la caméra
    d = 2.50
    render = scene.render
    aspect = float(render.resolution_x) / max(1.0, float(render.resolution_y))
    sw = cam.data.sensor_width
    lens = max(10.0, cam.data.lens)
    if cam.data.sensor_fit == 'VERTICAL':
        view_h = d * (cam.data.sensor_height / lens)
        view_w = view_h * aspect
    else:
        view_w = d * (sw / lens)
        view_h = view_w / aspect

    # Dimensions du panneau HUD proportionnelles au cadre (27 % de la largeur)
    card_w = view_w * 0.275 * ECHELLE_LEGENDE
    row_h  = card_w * 0.095
    n_rows = len(palette)
    hdr_h  = row_h * 1.65
    ftr_h  = row_h * 1.15
    card_h = hdr_h + n_rows * row_h + ftr_h + row_h * 0.55

    margin_x = view_w * 0.022
    margin_y = view_h * 0.032

    if POSITION_LEGENDE == "BAS_DROITE":
        cx =  0.5 * view_w - margin_x - 0.5 * card_w
        cy = -0.5 * view_h + margin_y + 0.5 * card_h
    elif POSITION_LEGENDE == "HAUT_GAUCHE":
        cx = -0.5 * view_w + margin_x + 0.5 * card_w
        cy =  0.5 * view_h - margin_y - 0.5 * card_h
    else:  # HAUT_DROITE (par défaut)
        cx =  0.5 * view_w - margin_x - 0.5 * card_w
        cy =  0.5 * view_h - margin_y - 0.5 * card_h

    # Empty racine parenté directement à la caméra active
    hud_root = bpy.data.objects.new("HUD_Legende_Reseaux_Root", None)
    hud_root.parent = cam
    hud_root.location = Vector((cx, cy, -d))
    hud_root.rotation_euler = (0.0, 0.0, 0.0)
    col_hud.objects.link(hud_root)

    # Matériaux HUD shadeless (aucune ombre, lisibilité parfaite sur tous rendus)
    m_bg     = make_shadeless_mat("Mat_HUD_Fond",      (0.03, 0.025, 0.022), alpha=0.88, emission_strength=0.9)
    m_border = make_shadeless_mat("Mat_HUD_Bordure",   (0.85, 0.32,  0.04),  alpha=1.0,  emission_strength=1.1)
    m_hdr    = make_shadeless_mat("Mat_HUD_Header",    (0.42, 0.11,  0.02),  alpha=0.96, emission_strength=1.0)
    m_white  = make_shadeless_mat("Mat_HUD_TexteBlanc",(0.98, 0.96,  0.94),  alpha=1.0,  emission_strength=1.2)
    m_cream  = make_shadeless_mat("Mat_HUD_TexteCreme",(0.98, 0.78,  0.52),  alpha=1.0,  emission_strength=1.1)

    # Cadre orange fin + fond sombre translucide
    create_box_obj("HUD_Cadre_Exterieur", (0, 0, -0.004), (card_w + 0.012, card_h + 0.012, 0.001), m_border, col_hud, parent=hud_root, no_shadow=True)
    create_box_obj("HUD_Fond_Sombre",     (0, 0, -0.002), (card_w,         card_h,         0.001), m_bg,     col_hud, parent=hud_root, no_shadow=True)

    # Bandeau en-tête SONATRACH
    top_y = 0.5 * card_h
    create_box_obj("HUD_Bandeau_Titre", (0, top_y - 0.5 * hdr_h, 0.000), (card_w, hdr_h, 0.001), m_hdr, col_hud, parent=hud_root, no_shadow=True)

    def add_hud_text(name, body, x_loc, y_loc, sz, mat, align_x='LEFT'):
        fc = bpy.data.curves.new(type="FONT", name=name)
        fc.body = body
        fc.size = sz
        fc.align_x = align_x
        fc.align_y = 'CENTER'
        ob = bpy.data.objects.new(name, fc)
        ob.parent = hud_root
        ob.location = Vector((x_loc, y_loc, 0.003))
        ob.data.materials.append(mat)
        if hasattr(ob, "visible_shadow"):
            ob.visible_shadow = False
        col_hud.objects.link(ob)
        return ob

    add_hud_text("HUD_Titre_1", "LEGENDE RESEAUX — POSTE S2", 0.0, top_y - hdr_h * 0.34, row_h * 0.56, m_white, 'CENTER')
    mode_lbl = "Code SONATRACH (DXF Annexe 1)" if CODE_COULEUR == "SONATRACH_DXF" else "Code Norme VRD NF P 98-332"
    add_hud_text("HUD_Titre_2", mode_lbl, 0.0, top_y - hdr_h * 0.75, row_h * 0.40, m_cream, 'CENTER')

    # Lignes de la légende (pastille couleur émissive + intitulé exact)
    y_cursor = top_y - hdr_h - row_h * 0.72
    x_swatch = -0.5 * card_w + card_w * 0.11
    x_text   = -0.5 * card_w + card_w * 0.21
    sw_w     = card_w * 0.12
    sw_h     = row_h * 0.44

    for key, (label, rgb, _) in palette.items():
        m_sw = make_shadeless_mat(f"Mat_HUD_Sw_{CODE_COULEUR}_{key}", rgb, 1.0, 1.4)
        create_box_obj(f"HUD_Swatch_{key}", (x_swatch, y_cursor, 0.002), (sw_w, sw_h, 0.002), m_sw, col_hud, parent=hud_root, no_shadow=True)
        add_hud_text(f"HUD_Label_{key}", label, x_text, y_cursor, row_h * 0.48, m_white, 'LEFT')
        y_cursor -= row_h

    # Note de pied de cartouche
    add_hud_text("HUD_Footer", "Z = 0,000 m DXF — Profondeur schematique (S1 requis)",
                 0.0, -0.5 * card_h + ftr_h * 0.50, row_h * 0.35, m_cream, 'CENTER')
    print(f"[OK] Légende HUD 3D parentée à '{cam.name}' ({POSITION_LEGENDE}).")


# ------------------------------------------------------------------------------
# PARTIE 3 : COUPES DE TRANCHÉES 3D (BOOLEAN + STRATIGRAPHIE + BLINDAGE)
# ------------------------------------------------------------------------------
def build_trench_cutaways(grounds, roads):
    if not grounds:
        print("[SKIP] Aucun maillage de terrain trouvé pour les coupes de tranchées.")
        return

    frame_mode = detect_scene_frame()
    col_tr = reset_collection("14_Coupe_Tranchee_Rendu")

    # Nettoyer d'éventuels anciens modificateurs Boolean de coupe
    for g in grounds:
        for mod in list(g.modifiers):
            if mod.name.startswith("Bool_Tranchee_"):
                g.modifiers.remove(mod)

    # Matériaux de coupe géologique, blindage métallique et balisage HSE
    m_soil_top = make_pbr_mat("Mat_Coupe_TerreVeg",   (0.28, 0.22, 0.14), roughness=0.95)
    m_soil_mid = make_pbr_mat("Mat_Coupe_Remblai",    (0.56, 0.38, 0.22), roughness=0.92)
    m_sand_bed = make_pbr_mat("Mat_Coupe_LitSable",   (0.82, 0.72, 0.45), roughness=0.95)
    m_shoring  = make_pbr_mat("Mat_Blindage_Acier",   (0.24, 0.27, 0.30), roughness=0.45, metallic=0.75)
    m_barrier  = make_pbr_mat("Mat_Balisage_HSE",     (0.95, 0.35, 0.02), roughness=0.35, emission=0.35)
    m_tag_red  = make_shadeless_mat("Mat_Tag_Tranchee", (0.95, 0.12, 0.08), 1.0, 1.3)

    # 2 Tranchées stratégiques exactes en coordonnées DXF :
    #   T1 : Coupe Rive NE (Rampe en U autour de P9 — expose Gaz RGG3 à 4 cm + Double UDE RIZ + HTA 30 kV)
    #   T2 : Coupe Talus S2 (entre P1 et P2 — expose la conduite Hydrocarbures 42" Brut + EAU-DRE)
    trenches_spec = [
        {
            "name": "Tranchee_T1_RampeU_RGG3_30kV",
            "dxf_center": (114.5, 94.5),
            "size_xy": (14.0, 14.5),     # Largeur 14 m x Longueur 14,5 m (recoupe RGG3, UDE et 30 kV !)
            "depth": 2.45,
            "label": "COUPE TRANCHEE T1 (RIVE NE)\nGaz RGG3 (4 cm de P9) + UDE RIZ + HTA 30 kV",
        },
        {
            "name": "Tranchee_T2_Talus_42_Brut",
            "dxf_center": (76.0, 32.5),
            "size_xy": (11.0, 10.0),     # Recoupe franchement la conduite 42" Brut devant P1/P2
            "depth": 2.45,
            "label": "COUPE TRANCHEE T2 (TALUS S2)\nConduite Hydrocarbures 42\" Brut (Z inconnu)",
        },
    ]

    all_surfs = grounds + roads
    t1_world_center = None

    for tr in trenches_spec:
        (cx, cy), rot_deg = dxf_xy_to_scene_xy(tr["dxf_center"][0], tr["dxf_center"][1], frame_mode)
        sx, sy = tr["size_xy"]
        depth = tr["depth"]
        z_surf = raycast_surface_z(cx, cy, all_surfs, 0.8)
        if tr["name"].startswith("Tranchee_T1"):
            t1_world_center = Vector((cx, cy, z_surf))

        # 1. Boîte de découpe booléenne (masquée au rendu, filaire en viewport)
        cutter = create_box_obj(
            f"Cutter_{tr['name']}",
            (cx, cy, z_surf - depth * 0.5 + 1.2),
            (sx, sy, depth + 2.6),
            None, col_tr, rot_z_deg=rot_deg
        )
        cutter.hide_render = True
        cutter.display_type = 'WIRE'

        for g in grounds:
            mod = g.modifiers.new(name=f"Bool_Tranchee_{tr['name']}", type='BOOLEAN')
            mod.operation = 'DIFFERENCE'
            mod.object = cutter
            if hasattr(mod, "solver"):
                mod.solver = 'EXACT'

        # 2. Caisson stratifié intérieur (fond en lit de sable + 3 strates de parois visibles au F12)
        root_t = bpy.data.objects.new(f"Structure_{tr['name']}", None)
        root_t.location = Vector((cx, cy, z_surf))
        root_t.rotation_euler = (0.0, 0.0, math.radians(rot_deg))
        col_tr.objects.link(root_t)

        # Fond de fouille (lit de sable jaune-ocre avertisseur)
        create_box_obj(f"{tr['name']}_Fond_Sable", (0, 0, -depth), (sx, sy, 0.16), m_sand_bed, col_tr, parent=root_t)

        # 4 parois stratifiées (épaisseur 0,18 m) : Terre végétale (0 -> -0,45 m), Remblai (-0,45 -> -1,65 m), Sable (-1,65 -> -depth)
        layers = [
            ("Strate_Veg",     -0.225, 0.45, m_soil_top),
            ("Strate_Remblai", -1.050, 1.20, m_soil_mid),
            ("Strate_Sable",   -0.5*(1.65 + depth), max(0.3, depth - 1.65), m_sand_bed),
        ]
        wt = 0.18
        for l_nm, z_mid, h_l, l_mat in layers:
            create_box_obj(f"{tr['name']}_{l_nm}_S", (0, -sy*0.5 - wt*0.5, z_mid), (sx + 2*wt, wt, h_l), l_mat, col_tr, parent=root_t)
            create_box_obj(f"{tr['name']}_{l_nm}_N", (0,  sy*0.5 + wt*0.5, z_mid), (sx + 2*wt, wt, h_l), l_mat, col_tr, parent=root_t)
            create_box_obj(f"{tr['name']}_{l_nm}_W", (-sx*0.5 - wt*0.5, 0, z_mid), (wt, sy, h_l),        l_mat, col_tr, parent=root_t)
            create_box_obj(f"{tr['name']}_{l_nm}_E", ( sx*0.5 + wt*0.5, 0, z_mid), (wt, sy, h_l),        l_mat, col_tr, parent=root_t)

        # Palplanches / Blindage métallique léger sur les bords supérieurs + barrières HSE orange
        for x_p in (-sx*0.45, 0.0, sx*0.45):
            create_box_obj(f"{tr['name']}_Blind_N_{x_p:.1f}", (x_p,  sy*0.5 - 0.08, -depth*0.45), (0.28, 0.12, depth*0.95), m_shoring, col_tr, parent=root_t)
            create_box_obj(f"{tr['name']}_Blind_S_{x_p:.1f}", (x_p, -sy*0.5 + 0.08, -depth*0.45), (0.28, 0.12, depth*0.95), m_shoring, col_tr, parent=root_t)

        # Balisage périphérique HSE orange vif (hauteur 1,0 m autour de la tranchée)
        bh = 0.95
        create_box_obj(f"{tr['name']}_Balise_N", (0,  sy*0.5 + 0.35, bh), (sx + 0.8, 0.08, 0.16), m_barrier, col_tr, parent=root_t)
        create_box_obj(f"{tr['name']}_Balise_S", (0, -sy*0.5 - 0.35, bh), (sx + 0.8, 0.08, 0.16), m_barrier, col_tr, parent=root_t)
        create_box_obj(f"{tr['name']}_Balise_W", (-sx*0.5 - 0.35, 0, bh), (0.08, sy + 0.8, 0.16), m_barrier, col_tr, parent=root_t)
        create_box_obj(f"{tr['name']}_Balise_E", ( sx*0.5 + 0.35, 0, bh), (0.08, sy + 0.8, 0.16), m_barrier, col_tr, parent=root_t)
        for dx_c in (-sx*0.5 - 0.35, sx*0.5 + 0.35):
            for dy_c in (-sy*0.5 - 0.35, sy*0.5 + 0.35):
                create_box_obj(f"{tr['name']}_Potelet_{dx_c:.1f}_{dy_c:.1f}", (dx_c, dy_c, 0.55), (0.10, 0.10, 1.15), m_shoring, col_tr, parent=root_t)

        # Étiquette 3D au-dessus de la tranchée
        fc = bpy.data.curves.new(type="FONT", name=f"Tag_{tr['name']}")
        fc.body = tr["label"]
        fc.size = 0.95
        fc.align_x = 'CENTER'
        fc.align_y = 'BOTTOM'
        fc.extrude = 0.04
        to = bpy.data.objects.new(f"Tag_{tr['name']}", fc)
        to.parent = root_t
        to.location = Vector((0.0, sy * 0.5 + 0.9, 1.55))
        to.rotation_euler = (math.radians(90), 0.0, 0.0)
        to.data.materials.append(m_tag_red)
        if hasattr(to, "visible_shadow"):
            to.visible_shadow = False
        col_tr.objects.link(to)

    # Caméra gros plan dédiée à la coupe de tranchée T1 (Gaz RGG3 + UDE + 30 kV)
    if t1_world_center is not None:
        cd = bpy.data.cameras.new("Cam_Coupe_Tranchee_F12")
        cd.lens = 34.0; cd.clip_start = 0.2; cd.clip_end = 3000.0
        co = bpy.data.objects.new("Cam_Coupe_Tranchee_F12", cd)
        co.location = t1_world_center + Vector((24.0, -22.0, 14.5))
        co.rotation_euler = (t1_world_center + Vector((0, 0, -0.5)) - co.location).to_track_quat('-Z', 'Y').to_euler()
        col_tr.objects.link(co)
        if ACTIVER_CAM_TRANCHEE:
            bpy.context.scene.camera = co

    print(f"[OK] 2 coupes de tranchées booléennes (T1 Rive NE + T2 42\" Brut) créées en repère {frame_mode}.")


# ------------------------------------------------------------------------------
# EXÉCUTION PRINCIPALE
# ------------------------------------------------------------------------------
def main():
    palette = PALETTES.get(CODE_COULEUR, PALETTES["SONATRACH_DXF"])
    grounds, roads = find_ground_meshes()

    # 1. Coupes de tranchées 3D en premier (pour basculer éventuellement la caméra avant de parenter le HUD)
    if CREER_COUPES_TRANCHEES:
        build_trench_cutaways(grounds, roads)

    # 2. Réseaux souterrains émissifs + transparence sol + marquage de surface
    n_nets, n_marks = configure_underground_networks(palette, grounds, roads)

    # 3. Légende 3D HUD fixe parentée à la caméra active
    if CREER_LEGENDE_HUD:
        build_camera_hud_legend(palette)

    bpy.context.view_layer.update()
    print("=" * 80)
    print(f"RENDU V2 CONFIGURÉ ({CODE_COULEUR}) : {n_nets} RÉSEAUX | {n_marks} MARQUAGES | HUD + 2 TRANCHÉES")
    print("-> Appuyez sur F12 (Render Image) pour générer votre rendu final complet !")
    print("=" * 80)


if __name__ == "__main__":
    main()
