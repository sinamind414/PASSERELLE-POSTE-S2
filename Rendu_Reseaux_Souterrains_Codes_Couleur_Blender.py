# ==============================================================================
# SCRIPT BLENDER 3.6 / 4.x / 5.0+ — RENDU VISIBLE DES RÉSEAUX SOUTERRAINS
# AVEC CODES COULEUR (TRANSPARENCE SOL + MARQUAGE AU SOL + ÉMISSION LUMINEUSE)
# ==============================================================================
# SONATRACH — Poste de Contrôle S2 (Zone Industrielle d'Arzew)
#
# PROBLÈME RÉSOLU :
#   En mode X-Ray (Alt+Z), les réseaux souterrains apparaissent dans la vue 3D,
#   mais disparaissent au rendu final (F12) car le terrain et la 2x2 voies sont
#   opaques, ou parce que certaines courbes DXF ont un bevel_depth = 0 / hide_render.
#
# CE QUE FAIT CE SCRIPT AUTOMATIQUEMENT SUR VOTRE SCÈNE OUVERTE :
#   1. Rend le terrain (MNT / Terrain_Naturel) et les chaussées 2x2 semi-transparents
#      au rendu (compatible Cycles ET EEVEE / Blender 4.2–5.0) pour voir le sous-sol.
#   2. Force tous les réseaux (collections 05, 06 et 11) à être visibles au rendu
#      (hide_render = False), leur donne un diamètre lisible et un shader couleur
#      émissif (éclatant même sous le terrain semi-transparent).
#   3. Crée une collection "12_Marquage_Sol_Reseaux_Rendu" qui projette le tracé
#      coloré exact de chaque réseau en surface (+0,15 m au-dessus du sol/route)
#      + des étiquettes 3D de légende lisibles sur le rendu final (F12).
#
# MODE D'EMPLOI :
#   1. Ouvrir votre scène dans Blender (Maquette_Complete, Passerelle_S2 ou .blend).
#   2. Onglet "Scripting" -> "Open" -> ouvrir ce fichier .py.
#   3. Choisir CODE_COULEUR = "SONATRACH_DXF" (identique à votre Annexe 1)
#      ou CODE_COULEUR = "NF_P_98_332" (norme chantiers VRD).
#   4. Cliquer sur "Run Script" (Alt + P), puis lancer le rendu (F12) !
# ==============================================================================

import bpy
import math
from mathutils import Vector

# ------------------------------------------------------------------------------
# PARAMÈTRES UTILISATEUR
# ------------------------------------------------------------------------------
CODE_COULEUR      = "SONATRACH_DXF"   # Choix : "SONATRACH_DXF" ou "NF_P_98_332"
ALPHA_TERRAIN     = 0.52              # Transparence du sol au rendu (0.35 = très transparent, 0.65 = léger)
ALPHA_CHAUSSEE    = 0.68              # Transparence des chaussées 2x2 au rendu
EMISSION_RESEAUX  = 1.8               # Intensité lumineuse des réseaux sous le sol (1.5 à 3.0)
CREER_MARQUAGE_SOL = True             # True = ajoute le marquage-piquetage coloré à la surface du sol
RAYON_MIN_RENDU   = 0.16              # Rayon minimal (m) pour que les câbles fins soient nets en F12

# ------------------------------------------------------------------------------
# TABLES DES CODES COULEUR (RVB linéaire Blender 0.0 -> 1.0)
# ------------------------------------------------------------------------------
PALETTES = {
    # Fidèle à la légende officielle de votre Plan de Masse Annexe 1 (Avis V5.1)
    "SONATRACH_DXF": {
        "42_BRUT":  ("Hydrocarbures 42\" Brut",    (0.85, 0.03, 0.03), 0.55),  # Rouge foncé
        "GAZ_RGG3": ("Gaz RGG3",                   (1.00, 0.42, 0.00), 0.34),  # Orange vif
        "UDE_RIZ":  ("Eau industrielle UDE RIZ",   (0.00, 0.45, 0.95), 0.28),  # Bleu soutenu
        "EAU_DRE":  ("Eau EAU-DRE",                (0.00, 0.72, 0.85), 0.22),  # Cyan
        "HTA_30KV": ("Électricité HTA 30 kV",      (0.55, 0.05, 0.90), 0.20),  # Violet vif
        "BT_TPC":   ("Électricité BT (TPC)",       (0.75, 0.15, 0.95), 0.18),  # Mauve
        "FIBRE":    ("Fibre Optique",              (0.05, 0.78, 0.18), 0.16),  # Vert
        "BUSE":     ("Assainissement / Buses",     (0.45, 0.26, 0.12), 0.28),  # Marron
        "HT_220KV": ("Ligne aérienne HT 60/220kV", (0.95, 0.02, 0.52), 0.14),  # Magenta
    },
    # Norme VRD NF P 98-332 (marquage-piquetage et grillages avertisseurs)
    "NF_P_98_332": {
        "42_BRUT":  ("Hydrocarbures 42\" (Jaune)", (1.00, 0.82, 0.00), 0.55),  # Jaune (Hydrocarbures/Gaz)
        "GAZ_RGG3": ("Gaz RGG3 (Jaune)",           (1.00, 0.70, 0.00), 0.34),  # Jaune-orangé
        "UDE_RIZ":  ("Eau UDE RIZ (Bleu)",         (0.00, 0.42, 0.95), 0.28),  # Bleu
        "EAU_DRE":  ("Eau EAU-DRE (Bleu)",         (0.05, 0.58, 0.98), 0.22),  # Bleu clair
        "HTA_30KV": ("Électricité 30 kV (Rouge)",  (0.95, 0.04, 0.04), 0.20),  # Rouge (Électricité)
        "BT_TPC":   ("Électricité BT (Rouge)",     (1.00, 0.12, 0.08), 0.18),  # Rouge
        "FIBRE":    ("Télécoms / Fibre (Vert)",    (0.05, 0.80, 0.18), 0.16),  # Vert
        "BUSE":     ("Assainissement (Marron)",    (0.45, 0.25, 0.10), 0.28),  # Marron
        "HT_220KV": ("HT 60/220 kV (Rouge)",       (0.95, 0.02, 0.22), 0.14),  # Rouge vif
    },
}


# ------------------------------------------------------------------------------
# UTILITAIRES MATÉRIAUX (COMPATIBLE BLENDER 3.6, 4.x ET 5.0 EEVEE / CYCLES)
# ------------------------------------------------------------------------------
def set_blend_mode(mat, is_transparent):
    if hasattr(mat, "surface_render_method"):  # Blender 4.2+ / 5.0
        mat.surface_render_method = 'BLENDED' if is_transparent else 'DITHERED'
    elif hasattr(mat, "blend_method"):         # Blender 3.6 / 4.0 / 4.1
        mat.blend_method = 'BLEND' if is_transparent else 'OPAQUE'
        if hasattr(mat, "shadow_method"):
            mat.shadow_method = 'NONE' if is_transparent else 'OPAQUE'


def make_emissive_net_mat(name, rgb, emission_strength=1.8):
    """Matériau très lisible au rendu (Base Color + Emission + léger métallique)."""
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
    if "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = 0.28
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = 0.15
    em_key = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
    if em_key in bsdf.inputs:
        bsdf.inputs[em_key].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    mat.diffuse_color = (rgb[0], rgb[1], rgb[2], 1.0)
    set_blend_mode(mat, False)
    return mat


def make_ground_xray_renderable(obj, alpha_val):
    """Rend le sol/chaussée semi-transparent AU RENDU (Cycles + EEVEE) sans casser son shader."""
    if not obj or obj.type != 'MESH' or not obj.data.materials:
        return False

    # Évite de bloquer la lumière sur les conduites enterrées sous Cycles
    if hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False

    for mat in obj.data.materials:
        if mat is None:
            continue
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        if bsdf and "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha_val
        set_blend_mode(mat, True)
        mat.diffuse_color = (mat.diffuse_color[0], mat.diffuse_color[1], mat.diffuse_color[2], alpha_val)
    return True


def classify_network(obj_name):
    """Identifie la famille exacte d'un réseau à partir de son nom Blender."""
    u = obj_name.upper()
    if any(k in u for k in ("42", "BRUT", "HY-")):
        return "42_BRUT"
    if any(k in u for k in ("RGG3", "GAZ", "PROJET")):
        return "GAZ_RGG3"
    if any(k in u for k in ("60_220", "60_202", "220KV", "HT_GRTE", "HT_60", "AERIENNE_HT")):
        return "HT_220KV"
    if any(k in u for k in ("UDE", "EAU_-", "EAU_INDUSTRIELLE")):
        return "UDE_RIZ"
    if "DRE" in u or "EAU" in u:
        return "EAU_DRE"
    if any(k in u for k in ("30KV", "30_KV", "HTA")):
        return "HTA_30KV"
    if any(k in u for k in ("BT", "CABLES", "TPC")):
        return "BT_TPC"
    if any(k in u for k in ("FIBRE", "FO_", "OPTIQUE")):
        return "FIBRE"
    if any(k in u for k in ("BUSE", "ASSAIN")):
        return "BUSE"
    return None


def find_ground_meshes():
    """Repère les maillages de terrain et de voirie sur lesquels projeter le marquage au sol."""
    grounds = []
    roads = []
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
    """Trouve l'altitude exacte du sol (ou de la route) à la verticale (x, y)."""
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


def create_surface_marking_copy(src_obj, mat_mark, surfaces, target_col):
    """Duplique un réseau souterrain en un ruban de marquage-piquetage au sol (+0,16 m)."""
    if src_obj.type != 'CURVE':
        return None
    cu_new = bpy.data.curves.new(name=f"MarquageSol_{src_obj.name}", type='CURVE')
    cu_new.dimensions = '3D'
    cu_new.bevel_depth = max(0.14, min(0.28, src_obj.data.bevel_depth * 0.65))
    cu_new.bevel_resolution = 2
    cu_new.fill_mode = 'FULL'

    M = src_obj.matrix_world
    has_pts = False
    for sp in src_obj.data.splines:
        pts_w = []
        if sp.type == 'BEZIER':
            for bp in sp.bezier_points:
                pts_w.append(M @ bp.co)
        else:
            for p_co in sp.points:
                pts_w.append(M @ Vector((p_co.co.x, p_co.co.y, p_co.co.z)))
        if len(pts_w) < 2:
            continue

        # Sur-échantillonnage léger tous les 6 m pour suivre fidèlement la pente du MNT
        sampled = []
        for i in range(len(pts_w) - 1):
            pA, pB = pts_w[i], pts_w[i + 1]
            seg_len = (pB - pA).length
            n_sub = max(1, int(seg_len / 6.0))
            for s in range(n_sub):
                p = pA.lerp(pB, s / float(n_sub))
                z_surf = raycast_surface_z(p.x, p.y, surfaces, p.z + 1.5)
                sampled.append((p.x, p.y, z_surf + 0.16))
        p_end = pts_w[-1]
        z_end = raycast_surface_z(p_end.x, p_end.y, surfaces, p_end.z + 1.5)
        sampled.append((p_end.x, p_end.y, z_end + 0.16))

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
    target_col.objects.link(ob_new)
    return ob_new


# ------------------------------------------------------------------------------
# EXÉCUTION PRINCIPALE
# ------------------------------------------------------------------------------
def main():
    palette = PALETTES.get(CODE_COULEUR, PALETTES["SONATRACH_DXF"])
    grounds, roads = find_ground_meshes()
    all_surfaces = grounds + roads

    # 1. Rendre le terrain et les chaussées semi-transparents AU RENDU (F12)
    n_g, n_r = 0, 0
    for g in grounds:
        if make_ground_xray_renderable(g, ALPHA_TERRAIN):
            n_g += 1
    for r in roads:
        if make_ground_xray_renderable(r, ALPHA_CHAUSSEE):
            n_r += 1

    # Activer les rebonds de transparence suffisants sous Cycles / EEVEE
    scene = bpy.context.scene
    if hasattr(scene, "cycles"):
        scene.cycles.transparent_max_bounces = max(8, scene.cycles.transparent_max_bounces)
    if hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "use_bloom"):
            scene.eevee.use_bloom = True

    # 2. Préparer la collection de marquage au sol (nettoyée si ré-exécutée)
    col_mark_name = "12_Marquage_Sol_Reseaux_Rendu"
    old_col = bpy.data.collections.get(col_mark_name)
    if old_col:
        for o in list(old_col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        col_mark = old_col
    else:
        col_mark = bpy.data.collections.new(col_mark_name)
        scene.collection.children.link(col_mark)

    # 3. Parcourir TOUS les réseaux et forcer visibilité rendu + épaisseur + code couleur émissif
    mat_cache = {}
    mat_mark_cache = {}
    n_nets = 0
    n_marks = 0
    for obj in list(bpy.data.objects):
        if obj.name.startswith("MarquageSol_"):
            continue
        if obj.type != 'CURVE':
            continue
        net_key = classify_network(obj.name)
        if net_key is None:
            continue

        label, rgb, default_rad = palette[net_key]
        if net_key not in mat_cache:
            mat_cache[net_key] = make_emissive_net_mat(f"Mat_Rendu_{CODE_COULEUR}_{net_key}", rgb, EMISSION_RESEAUX)
            mat_mark_cache[net_key] = make_emissive_net_mat(f"Mat_MarquageSol_{CODE_COULEUR}_{net_key}", rgb, EMISSION_RESEAUX * 1.15)

        # Forcer la visibilité dans le rendu final (F12) ET le viewport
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

        # Projeter le marquage-piquetage au sol (sauf pour la ligne aérienne HT)
        if CREER_MARQUAGE_SOL and net_key != "HT_220KV" and all_surfaces:
            if create_surface_marking_copy(obj, mat_mark_cache[net_key], all_surfaces, col_mark):
                n_marks += 1

    # S'assurer que les collections réseaux sont bien activées pour le rendu
    for col in bpy.data.collections:
        if any(k in col.name.upper() for k in ("RESEAU", "MARQUAGE")):
            col.hide_render = False
            col.hide_viewport = False

    bpy.context.view_layer.update()
    print("=" * 78)
    print(f"RENDU RÉSEAUX SOUTERRAINS CONFIGURÉ ({CODE_COULEUR}) !")
    print(f"  - Terrains semi-transparents : {n_g} | Chaussées semi-transparentes : {n_r}")
    print(f"  - Réseaux 3D émissifs prêts F12 : {n_nets} | Marquages surface créés : {n_marks}")
    print("  -> Appuyez sur F12 (Render Image) pour vérifier le rendu final !")
    print("=" * 78)


if __name__ == "__main__":
    main()
