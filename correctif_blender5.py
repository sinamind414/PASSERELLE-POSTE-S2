# ==============================================================================
# SCRIPT CORRECTIF BLENDER 5.0 — maquette_S2_fusionnee.blend
# Corrige : Stade (1000x600 -> 100x60 m), 62 arbres vides, recalage & mise en
# relief des 104 réseaux DXF, doublons voirie/réseaux et transparence Blender 5
# ==============================================================================

import bpy
import bmesh
import math
from mathutils import Vector, Matrix

# ------------------------------------------------------------------------------
# UTILITAIRES BLENDER 5.0
# ------------------------------------------------------------------------------
def set_mat_alpha_b5(mat, alpha):
    """Active la transparence proprement sous Blender 4.2 / 5.0 (EEVEE Next)."""
    if not mat or not mat.use_nodes:
        return
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED' if alpha < 1.0 else 'DITHERED'
    elif hasattr(mat, "blend_method"):
        mat.blend_method = 'BLEND' if alpha < 1.0 else 'OPAQUE'
    mat.diffuse_color = (mat.diffuse_color[0], mat.diffuse_color[1], mat.diffuse_color[2], alpha)


def make_mat(name, rgba, roughness=0.5, metallic=0.0, alpha=1.0, emission=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (rgba[0], rgba[1], rgba[2], 1.0)
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = roughness
        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = metallic
        if emission > 0.0:
            em_key = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
            if em_key in bsdf.inputs:
                bsdf.inputs[em_key].default_value = (rgba[0], rgba[1], rgba[2], 1.0)
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission
    mat.diffuse_color = (rgba[0], rgba[1], rgba[2], alpha)
    set_mat_alpha_b5(mat, alpha)
    return mat


def rebuild_box_mesh(obj, center_xyz, size_xyz, mat=None):
    """Remplace la géométrie d'un objet par un pavé exact (scale remis à 1,1,1)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size_xyz), verts=bm.verts)
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    obj.location = Vector(center_xyz)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)
    if mat:
        obj.data.materials.clear()
        obj.data.materials.append(mat)


# Profil altimétrique local de référence (centré sur OX=81.5, OY=67.5, OZ=22.0)
TN_Y = [-57.5, -48.5, -43.61, -41.44, -33.19, -25.89, -20.09, -10.05, -6.5, 7.23, 16.5, 20.16, 27.5, 180.0]
TN_Z = [5.75,  5.70,  5.59,   5.51,   3.57,   1.86,   1.08,   0.29,   0.45, 0.65, 0.73, 0.79,  0.85, 0.90]

def est_ground_z(y_loc):
    if y_loc <= TN_Y[0]:
        return TN_Z[0]
    if y_loc >= TN_Y[-1]:
        return TN_Z[-1]
    for i in range(len(TN_Y) - 1):
        if TN_Y[i] <= y_loc <= TN_Y[i + 1]:
            t = (y_loc - TN_Y[i]) / (TN_Y[i + 1] - TN_Y[i])
            return TN_Z[i] + t * (TN_Z[i + 1] - TN_Z[i])
    return 0.85


# ------------------------------------------------------------------------------
# CORRECTION 1 : STADE SONATRACH (1000x600 m -> 100x60 m RÉGLEMENTAIRE)
# ------------------------------------------------------------------------------
def fix_stadium():
    col = bpy.data.collections.get("10_Amenagement_Reel")
    if not col:
        print("[SKIP] Collection 10_Amenagement_Reel introuvable.")
        return

    # Centre exact mesuré depuis Stade_but (-71.54 / +28.46) et Stade_bord (117.14 / 177.14)
    cx, cy, cz = -21.54, 147.14, -1.65
    L, W = 100.0, 60.0  # Dimensions réglementaires exactes du stade

    mat_gazon = make_mat("Mat_Stade_Gazon", (0.12, 0.42, 0.14), roughness=0.90)
    mat_ligne = make_mat("Mat_Stade_Ligne_Blanche", (0.96, 0.96, 0.96), roughness=0.55)

    fixes = {
        "Stade_SONATRACH": ((cx, cy, cz - 0.10),          (L + 8.0, W + 8.0, 0.20), mat_gazon),
        "Stade_bord":      ((cx, cy - W * 0.5, cz + 0.02),(L,       0.35,    0.04), mat_ligne),
        "Stade_bord.001":  ((cx, cy + W * 0.5, cz + 0.02),(L,       0.35,    0.04), mat_ligne),
        "Stade_milieu":    ((cx, cy, cz + 0.02),          (0.35,    W,       0.04), mat_ligne),
        "Stade_but":       ((cx - L * 0.5, cy, cz + 0.02),(0.35,    W,       0.04), mat_ligne),
        "Stade_but.001":   ((cx + L * 0.5, cy, cz + 0.02),(0.35,    W,       0.04), mat_ligne),
    }

    fixed = 0
    for name, (pos, dim, mat) in fixes.items():
        obj = bpy.data.objects.get(name)
        if obj and obj.type == 'MESH':
            rebuild_box_mesh(obj, pos, dim, mat)
            fixed += 1

    print(f"[OK] 10_Amenagement_Reel : {fixed} objets stade remis à 100 x 60 m (centre {cx}, {cy}).")


# ------------------------------------------------------------------------------
# CORRECTION 2 : 62 ARBRES VIDES (Arbre_DXF_00..61 -> PALMIERS / ARBRES 3D)
# ------------------------------------------------------------------------------
def create_tree_mesh():
    m_name = "Mesh_Arbre_Arzew_3D"
    if m_name in bpy.data.meshes:
        return bpy.data.meshes[m_name]

    mesh = bpy.data.meshes.new(m_name)
    bm = bmesh.new()

    # Tronc (H = 4,2 m, r_base = 0,24 m, r_top = 0,16 m)
    ret_t = bmesh.ops.create_cone(
        bm, cap_ends=True, segments=8, radius1=0.24, radius2=0.16, depth=4.2
    )
    bmesh.ops.translate(bm, verts=ret_t["verts"], vec=Vector((0, 0, 2.1)))
    for f in bm.faces:
        f.material_index = 0

    # Houppier / Couronne (sphère aplatie r = 2,1 m à Z = 4,8 m)
    prev_faces = set(bm.faces)
    ret_c = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=2.1)
    bmesh.ops.scale(bm, verts=ret_c["verts"], vec=Vector((1.0, 1.0, 0.72)))
    bmesh.ops.translate(bm, verts=ret_c["verts"], vec=Vector((0, 0, 4.9)))
    for f in bm.faces:
        if f not in prev_faces:
            f.material_index = 1

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    mat_trunk = make_mat("Mat_Arbre_Tronc", (0.34, 0.22, 0.12), roughness=0.92)
    mat_leaf  = make_mat("Mat_Arbre_Feuillage", (0.14, 0.36, 0.12), roughness=0.82)
    mesh.materials.append(mat_trunk)
    mesh.materials.append(mat_leaf)
    return mesh


def fix_empty_trees():
    col = bpy.data.collections.get("09_Topo_Reel_DXF")
    if not col:
        print("[SKIP] Collection 09_Topo_Reel_DXF introuvable.")
        return

    tree_mesh = create_tree_mesh()
    replaced = 0
    for obj in list(col.objects):
        if obj.name.startswith("Arbre_DXF_"):
            is_empty = (obj.type != 'MESH') or (len(obj.data.vertices) == 0)
            if is_empty:
                loc = obj.location.copy()
                name = obj.name
                bpy.data.objects.remove(obj, do_unlink=True)
                new_ob = bpy.data.objects.new(name, tree_mesh)
                new_ob.location = loc
                col.objects.link(new_ob)
                replaced += 1

    print(f"[OK] 09_Topo_Reel_DXF : {replaced} arbres vides convertis en arbres 3D instanciés.")


# ------------------------------------------------------------------------------
# CORRECTION 3 : RECALAGE & MISE EN RELIEF 3D DES 104 RÉSEAUX DXF EXACT
# ------------------------------------------------------------------------------
def get_curve_centroid_xy(objs):
    pts = []
    for o in objs:
        if o.type == 'CURVE':
            M = o.matrix_world
            for sp in o.data.splines:
                if sp.type == 'BEZIER':
                    for bp in sp.bezier_points:
                        p = M @ bp.co
                        pts.append((p.x, p.y))
                else:
                    for p_co in sp.points:
                        p = M @ Vector((p_co.co.x, p_co.co.y, p_co.co.z))
                        pts.append((p.x, p.y))
    if not pts:
        return None
    return Vector((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)))


def fix_dxf_networks():
    col_dxf = bpy.data.collections.get("11_Reseaux_DXF_Exact")
    if not col_dxf:
        print("[SKIP] Collection 11_Reseaux_DXF_Exact introuvable.")
        return

    # 1. Calcul automatique du décalage DY en comparant 42" Brut (HY-) et RGG3 (PROJET)
    #    à leurs ordonnées réelles dans le repère recentré (HY-42" ≈ -36.35 m, RGG3 ≈ +21.72 m)
    hy_objs = [o for o in col_dxf.objects if "HY-" in o.name]
    rgg_objs = [o for o in col_dxf.objects if "PROJET" in o.name]

    shifts_y = []
    c_hy = get_curve_centroid_xy(hy_objs)
    if c_hy:
        shifts_y.append(-36.35 - c_hy.y)
    c_rgg = get_curve_centroid_xy(rgg_objs)
    if c_rgg:
        shifts_y.append(21.72 - c_rgg.y)

    dy_shift = sum(shifts_y) / len(shifts_y) if shifts_y else 115.0
    dx_shift = 0.0

    # Styles exacts par famille de réseau (rayon en m, profondeur sous TN ou +hauteur HT, matériau)
    styles = [
        ("HY-",     0.535, -1.50, make_mat("Mat_DXF_42_Brut",   (0.75, 0.04, 0.04), 0.30, 0.40)),
        ("PROJET",  0.300, -1.55, make_mat("Mat_DXF_Gaz_RGG3",  (0.95, 0.48, 0.02), 0.35, 0.30)),
        ("EAU_-",   0.250, -1.45, make_mat("Mat_DXF_UDE_RIZ",   (0.02, 0.42, 0.80), 0.35, 0.25)),
        ("EAU-DRE", 0.180, -1.40, make_mat("Mat_DXF_EAU_DRE",   (0.00, 0.62, 0.70), 0.40, 0.20)),
        ("EAU",     0.220, -1.45, make_mat("Mat_DXF_EAU",       (0.05, 0.50, 0.85), 0.35, 0.20)),
        ("60_202",  0.100, +16.0, make_mat("Mat_DXF_HT_GRTE",   (0.88, 0.05, 0.45), 0.25, 0.0, 1.0, 1.2)),
        ("30_KV",   0.140, -1.15, make_mat("Mat_DXF_HTA_30kV",  (0.45, 0.10, 0.65), 0.40, 0.0, 1.0, 0.3)),
        ("CABLES",  0.110, -1.00, make_mat("Mat_DXF_BT_TPC",    (0.62, 0.22, 0.75), 0.45, 0.0)),
        ("FIBRE",   0.090, -0.90, make_mat("Mat_DXF_Fibre",     (0.10, 0.58, 0.18), 0.40, 0.0)),
        ("BUSE",    0.260, -1.80, make_mat("Mat_DXF_Buse",      (0.18, 0.24, 0.55), 0.75, 0.0)),
    ]
    default_style = (0.12, -1.20, make_mat("Mat_DXF_Reseau_Autre", (0.50, 0.50, 0.55), 0.50))

    updated = 0
    for obj in col_dxf.objects:
        if obj.type != 'CURVE':
            continue
        # Appliquer le décalage planimétrique
        obj.location.x += dx_shift
        obj.location.y += dy_shift
        obj.location.z = 0.0

        # Choisir le style correspondant au calque
        rad, dz_rel, mat = default_style
        uname = obj.name.upper()
        for key, r_k, dz_k, m_k in styles:
            if key in uname:
                rad, dz_rel, mat = r_k, dz_k, m_k
                break

        # Projeter chaque point de la courbe sur le relief (souterrain ou HT aérien)
        cu = obj.data
        cu.dimensions = '3D'
        cu.bevel_depth = rad
        cu.bevel_resolution = 4
        cu.fill_mode = 'FULL'
        cu.materials.clear()
        cu.materials.append(mat)

        for sp in cu.splines:
            if sp.type == 'BEZIER':
                for bp in sp.bezier_points:
                    y_w = obj.location.y + bp.co.y
                    z_target = est_ground_z(y_w) + dz_rel
                    dz_delta = z_target - bp.co.z
                    bp.co.z = z_target
                    bp.handle_left.z += dz_delta
                    bp.handle_right.z += dz_delta
            else:
                for p_co in sp.points:
                    y_w = obj.location.y + p_co.co.y
                    p_co.co.z = est_ground_z(y_w) + dz_rel
        updated += 1

    # Masquer les doublons souterrains schématiques de 05_Reseaux_Enterres_et_HT
    # (on garde uniquement les pylônes et la ligne HT 3D avec flèche caténaire)
    col_05 = bpy.data.collections.get("05_Reseaux_Enterres_et_HT")
    hidden_05 = 0
    if col_05:
        for obj in col_05.objects:
            if not any(k in obj.name for k in ("Pylone", "Bras_HT", "Ligne_Aerienne")):
                obj.hide_viewport = True
                obj.hide_render = True
                hidden_05 += 1

    print(f"[OK] 11_Reseaux_DXF_Exact : {updated} réseaux recalés (dY={dy_shift:+.2f} m) et mis en 3D.")
    print(f"[OK] 05_Reseaux_Enterres_et_HT : {hidden_05} doublons schématiques masqués (pylônes HT conservés).")


# ------------------------------------------------------------------------------
# CORRECTION 4 : TRANSPARENCE BLENDER 5.0, CLIPPING CAMÉRAS & DOUBLONS VOIRIE
# ------------------------------------------------------------------------------
def fix_blender5_display():
    # Réparer les matériaux translucides (zones de grutage, gabarit 14m, ascenseur, terrain)
    alpha_targets = {
        "Mat_Zone_Grue_G1_G6":  0.38,
        "Mat_Gabarit_14m_Choc": 0.22,
        "Mat_Ascenseur_DXF":    0.55,
        "Mat_Terrain_Arzew":    0.80,
    }
    for mname, a_val in alpha_targets.items():
        mat = bpy.data.materials.get(mname)
        if mat:
            set_mat_alpha_b5(mat, a_val)

    # Augmenter clip_end pour couvrir toute la topo réelle (jusqu'à 354 m)
    for cam in bpy.data.cameras:
        cam.clip_end = 2500.0
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.clip_end = 2500.0

    # Option propre : regrouper les courbes de voirie réelle en rendu discret pour éviter le Z-fighting
    col_09 = bpy.data.collections.get("09_Topo_Reel_DXF")
    if col_09:
        mat_topo = make_mat("Mat_Topo_Reel_Ligne", (0.75, 0.45, 0.20), 0.7)
        for obj in col_09.objects:
            if obj.type == 'CURVE' and (obj.name.startswith("Courbe_niveau") or obj.name.startswith("Voirie_reelle")):
                obj.data.bevel_depth = max(obj.data.bevel_depth, 0.08)
                if len(obj.data.materials) == 0:
                    obj.data.materials.append(mat_topo)

    print("[OK] Matériaux Blender 5.0 (surface_render_method) et clipping 2500 m appliqués.")


# ------------------------------------------------------------------------------
# LANCEMENT
# ------------------------------------------------------------------------------
def main():
    fix_stadium()
    fix_empty_trees()
    fix_dxf_networks()
    fix_blender5_display()
    bpy.context.view_layer.update()
    print("=" * 72)
    print("CORRECTION COMPLÈTE TERMINÉE — Enregistrez sous maquette_S2_corrigee.blend")
    print("=" * 72)


if __name__ == "__main__":
    main()
