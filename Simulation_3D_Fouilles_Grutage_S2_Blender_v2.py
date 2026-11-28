# ==============================================================================
# SCRIPT BLENDER 3D ANIMÉ (V2 CORRIGÉE) — SIMULATION FOUILLES & GRUTAGE 350 T
# ALIGNEMENT AUTOMATIQUE SUR LA PASSERELLE (MNT RÉEL -22,95° OU REPÈRE DXF 0°)
# ==============================================================================
# SONATRACH — Activité Liquéfaction & Séparation / DRI Arzew (Poste Contrôle S2)
# Compatibilité : Blender 3.6, 4.0, 4.2, 4.3 et 5.0+
#
# CORRECTION APPORTÉE (V2) :
#   - Dans la V1, les engins étaient placés dans le repère DXF droit (0°, X=0, Y=0),
#     ce qui les décalait d'environ 115 m si votre scène ouverte utilisait le MNT
#     réel incliné à -22,95° (où la passerelle est centrée autour de X=100, Y=58,8).
#   - Cette V2 supprime automatiquement l'ancienne collection mal placée, détecte
#     directement la position et l'orientation exactes de la passerelle déjà présente
#     dans votre scène (via les semelles P4/P5/P6 ou le MNT 2,5 m), cale les engins
#     et les 15 fosses au millimètre contre la passerelle, puis plaque chaque engin
#     sur la pente réelle du terrain par raycast vertical !
#
# MODE D'EMPLOI :
#   1. Ouvrir votre scène (Maquette_Complete_MNT_Reel..., Passerelle_S2... ou .blend).
#   2. Onglet "Scripting" -> "Open" -> sélectionner ce fichier .py.
#   3. Cliquer sur "Run Script" (Alt + P).
#   4. Appuyer sur ESPACE pour lancer l'animation (240 frames) et Alt+Z pour X-Ray.
# ==============================================================================

import bpy
import bmesh
import math
from mathutils import Vector

# ------------------------------------------------------------------------------
# PARAMÈTRES D'ORIGINE & REPÈRES (AUTODÉTECTION ACTIVE)
# ------------------------------------------------------------------------------
FORCE_MODE = "AUTO"  # "AUTO" (recommandé), "MNT_ALIGNED" (-22,95°) ou "DXF_STRAIGHT" (0°)

# Paramètres de secours si la scène ne contient pas encore les semelles P4/P5/P6
MNT_ANCHOR_DXF = (81.50, 74.73)
MNT_ANCHOR_WLD = (100.00, 58.80)
MNT_ROT_DEG    = -22.95

DXF_OX, DXF_OY, DXF_OZ = 81.50, 67.50, 22.00

TN_Y = [10.0, 19.0, 23.89, 26.06, 34.31, 41.61, 47.41, 57.45, 61.0, 74.73, 84.0, 87.66, 95.0, 145.0]
TN_Z = [27.75, 27.70, 27.59, 27.51, 25.57, 23.86, 23.08, 22.29, 22.45, 22.65, 22.73, 22.79, 22.85, 22.90]


def fallback_terrain_z(y_dxf):
    if y_dxf <= TN_Y[0]: return TN_Z[0] - DXF_OZ
    if y_dxf >= TN_Y[-1]: return TN_Z[-1] - DXF_OZ
    for i in range(len(TN_Y) - 1):
        if TN_Y[i] <= y_dxf <= TN_Y[i + 1]:
            t = (y_dxf - TN_Y[i]) / (TN_Y[i + 1] - TN_Y[i])
            return (TN_Z[i] + t * (TN_Z[i + 1] - TN_Z[i])) - DXF_OZ
    return 0.85


# ------------------------------------------------------------------------------
# DÉTECTION AUTOMATIQUE DU REPÈRE EXACT DE LA PASSERELLE DANS LA SCÈNE
# ------------------------------------------------------------------------------
def find_pier_world_xy(prefix):
    for obj in bpy.data.objects:
        if obj.name.startswith(prefix):
            p = obj.matrix_world.translation
            return Vector((p.x, p.y))
    return None


def compute_scene_transform():
    """
    Calcule automatiquement la transformation rigide (X_dxf, Y_dxf) -> (X_w, Y_w, rot_deg)
    en lisant directement les semelles P5/P6/P4 présentes dans la scène ouverte.
    """
    if FORCE_MODE == "MNT_ALIGNED":
        return ("MNT_ALIGNED", MNT_ANCHOR_DXF, MNT_ANCHOR_WLD, MNT_ROT_DEG)
    if FORCE_MODE == "DXF_STRAIGHT":
        return ("DXF_STRAIGHT", (DXF_OX, DXF_OY), (0.0, 0.0), 0.0)

    # 1. Méthode la plus fiable : mesurer directement sur les semelles existantes de la scène !
    p5 = find_pier_world_xy("Semelle_P05")
    p6 = find_pier_world_xy("Semelle_P06")
    p4 = find_pier_world_xy("Semelle_P04")

    if p5 is not None and (p6 is not None or p4 is not None):
        if p6 is not None:
            v_w = p6 - p5
        else:
            v_w = p5 - p4
        # Dans le repère DXF, l'axe de P4 -> P5 -> P6 pointe strictement vers +Y (angle 90°)
        ang_y_rad = math.atan2(v_w.y, v_w.x)
        rot_deg = math.degrees(ang_y_rad - math.pi * 0.5)
        # Normaliser dans [-180, 180]
        rot_deg = ((rot_deg + 180.0) % 360.0) - 180.0
        return ("AUTO_FROM_PIERS", (81.50, 74.73), (p5.x, p5.y), rot_deg)

    # 2. Secours si la scène contient le MNT réel 2,5 m sans les semelles
    if bpy.data.objects.get("MNT_Reel_Grille_2m5") is not None:
        return ("MNT_ALIGNED", MNT_ANCHOR_DXF, MNT_ANCHOR_WLD, MNT_ROT_DEG)

    # 3. Secours repère DXF droit (Passerelle_S2_Arzew_SONATRACH_3D.py)
    return ("DXF_STRAIGHT", (DXF_OX, DXF_OY), (0.0, 0.0), 0.0)


def find_ground_surfaces():
    surfs = []
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        u = o.name.upper()
        if any(k in u for k in ("MNT_REEL", "TERRAIN_NATUREL", "CHAUSSEE_2X2", "HIGHWAY_2X2_CHAUSSEE", "TERRE_PLEIN_CENTRAL")):
            surfs.append(o)
    return surfs


def raycast_z(x, y, surfaces, fallback_z):
    best_z = None
    origin = Vector((x, y, 250.0))
    direction = Vector((0.0, 0.0, -1.0))
    for surf in surfaces:
        inv_m = surf.matrix_world.inverted()
        hit, loc, _, _ = surf.ray_cast(inv_m @ origin, (inv_m.to_3x3() @ direction).normalized())
        if hit:
            wz = (surf.matrix_world @ loc).z
            if best_z is None or wz > best_z:
                best_z = wz
    return best_z if best_z is not None else fallback_z


# ------------------------------------------------------------------------------
# UTILITAIRES BLENDER (COLLECTIONS, MATÉRIAUX, PRIMITIVES)
# ------------------------------------------------------------------------------
def reset_collection(name):
    col = bpy.data.collections.get(name)
    if col is not None:
        for obj in list(col.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        return col
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def make_mat(name, rgba, roughness=0.45, metallic=0.1, alpha=1.0, emission=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (rgba[0], rgba[1], rgba[2], 1.0)
        if "Roughness" in bsdf.inputs: bsdf.inputs["Roughness"].default_value = roughness
        if "Metallic" in bsdf.inputs:  bsdf.inputs["Metallic"].default_value = metallic
        if "Alpha" in bsdf.inputs:     bsdf.inputs["Alpha"].default_value = alpha
        if emission > 0.0:
            k = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
            if k in bsdf.inputs: bsdf.inputs[k].default_value = (rgba[0], rgba[1], rgba[2], 1.0)
            if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value = emission
    if alpha < 1.0:
        if hasattr(mat, "surface_render_method"): mat.surface_render_method = 'BLENDED'
        elif hasattr(mat, "blend_method"):        mat.blend_method = 'BLEND'
    mat.diffuse_color = (rgba[0], rgba[1], rgba[2], alpha)
    return mat


def add_box(name, loc_v, size_xyz, mat, col, parent=None, rot_euler=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size_xyz), verts=bm.verts)
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.location = Vector(loc_v)
    obj.rotation_euler = rot_euler
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return link_obj(obj, col)


def add_cyl(name, loc_v, rad, depth, mat, col, parent=None, rot_euler=(0, 0, 0), segs=16):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=rad, radius2=rad, depth=depth)
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.location = Vector(loc_v)
    obj.rotation_euler = rot_euler
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return link_obj(obj, col)


# ------------------------------------------------------------------------------
# CONSTRUCTION DES ENGINS 3D ALIGNÉS SUR LA PASSERELLE ET PLAQUÉS SUR LE MNT
# ------------------------------------------------------------------------------
def build_excavator_3d(name, pos_w, yaw_world_deg, col, mats):
    root = bpy.data.objects.new(f"{name}_Root", None)
    root.location = pos_w
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_world_deg))
    link_obj(root, col)

    # 2 Chenilles (4,4 x 0,7 x 0,9 m) + châssis
    add_box(f"{name}_Chenille_G", (0, -1.15, 0.45), (4.4, 0.70, 0.90), mats["dark"], col, root)
    add_box(f"{name}_Chenille_D", (0,  1.15, 0.45), (4.4, 0.70, 0.90), mats["dark"], col, root)
    add_box(f"{name}_Chassis",    (0,  0.00, 0.65), (2.6, 2.00, 0.45), mats["dark"], col, root)

    turret = bpy.data.objects.new(f"{name}_Tourelle", None)
    turret.location = Vector((0, 0, 1.05))
    turret.parent = root
    link_obj(turret, col)

    add_box(f"{name}_Corps",   (-0.3,  0.0,  0.65), (3.4, 2.5, 1.25), mats["yellow"], col, turret)
    add_box(f"{name}_Cabine",  ( 0.5,  0.65, 1.65), (1.7, 1.05, 1.40), mats["glass"],  col, turret)
    add_box(f"{name}_Fleche",  ( 3.2, -0.15, 2.40), (5.6, 0.48, 0.55), mats["yellow"], col, turret, (0, math.radians(-26), 0))
    add_box(f"{name}_Balanc",  ( 6.1, -0.15, 1.65), (3.6, 0.38, 0.42), mats["orange"], col, turret, (0, math.radians(52), 0))
    add_box(f"{name}_Godet",   ( 7.2, -0.15, 0.25), (1.1, 1.15, 0.95), mats["dark"],   col, turret)
    add_cyl(f"{name}_Alerte",  ( 0.0,  0.0,  0.10), 3.4, 0.06, mats["alert_red"], col, root, segs=32)
    return root, turret


def build_mixer_truck_3d(name, pos_w, yaw_world_deg, col, mats):
    root = bpy.data.objects.new(f"{name}_Root", None)
    root.location = pos_w
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_world_deg))
    link_obj(root, col)

    add_box(f"{name}_Chassis", ( 0.0, 0, 0.85), (8.4, 2.45, 0.65), mats["dark"],   col, root)
    add_box(f"{name}_Cabine",  ( 3.1, 0, 2.05), (2.2, 2.40, 2.15), mats["orange"], col, root)
    add_cyl(f"{name}_Tambour", (-1.1, 0, 2.35), 1.15, 5.2, mats["white"], col, root, (0, math.radians(76), 0), segs=18)
    add_cyl(f"{name}_Alerte",  ( 0.0, 0, 0.08), 4.6, 0.05, mats["alert_red"], col, root, segs=28)
    return root


def build_crane_350t_3d(name, pos_w, yaw_world_deg, col, mats):
    """Grue mobile 350 T déployée sur G3 (stabilisateurs 10x10 m + flèche 30 m + travée 55 T)."""
    root = bpy.data.objects.new(f"{name}_Root", None)
    root.location = pos_w
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_world_deg))
    link_obj(root, col)

    add_box(f"{name}_Porteur",        (0,  0.0, 1.15), (3.0, 13.5, 1.35), mats["yellow"], col, root)
    add_box(f"{name}_Cabine_Porteur", (0, -6.2, 1.85), (2.9,  2.2, 1.85), mats["glass"],  col, root)

    for ang_d in (45, -45):
        add_box(f"{name}_Stab_{ang_d}", (0, 0, 0.65), (12.8, 0.65, 0.55), mats["dark"], col, root, (0, 0, math.radians(ang_d)))
    for dx in (-4.5, 4.5):
        for dy in (-4.5, 4.5):
            add_box(f"{name}_Patin_{dx}_{dy}", (dx, dy, 0.20), (1.6, 1.6, 0.35), mats["red_solid"], col, root)
    add_box(f"{name}_Emprise_10x10", (0, 0, 0.08), (10.0, 10.0, 0.06), mats["alert_red"], col, root)

    turret = bpy.data.objects.new(f"{name}_Tourelle", None)
    turret.location = Vector((0, 0, 2.0))
    turret.parent = root
    link_obj(turret, col)

    add_box(f"{name}_Tourelle_Corps", ( 0.0, 0, 1.0), (3.1, 5.4, 1.8), mats["orange"], col, turret)
    add_box(f"{name}_Contrepoids",    (-3.2, 0, 1.4), (2.2, 3.6, 2.4), mats["dark"],   col, turret)

    boom_len = 30.0
    elev = math.radians(55.0)
    bx = 0.5 * boom_len * math.cos(elev)
    bz = 1.6 + 0.5 * boom_len * math.sin(elev)
    add_box(f"{name}_Fleche_30m", (bx, 0, bz), (boom_len, 1.15, 1.35), mats["yellow"], col, turret, (0, -elev, 0))

    tip_x = boom_len * math.cos(elev)
    tip_z = 1.6 + boom_len * math.sin(elev)
    hook_z = 9.5
    add_cyl(f"{name}_Cable_Levage",        (tip_x, 0, 0.5 * (tip_z + hook_z)), 0.08, tip_z - hook_z, mats["dark"], col, turret)
    add_box(f"{name}_Travee_Suspendue_55T",(tip_x, 0, hook_z - 1.2), (4.4, 18.0, 2.6), mats["steel_dark"], col, turret)
    add_cyl(f"{name}_Zone_Sous_Charge",    (tip_x, 0, -1.8), 6.5, 0.08, mats["alert_red"], col, turret, segs=32)
    return root, turret


# ------------------------------------------------------------------------------
# EXÉCUTION PRINCIPALE
# ------------------------------------------------------------------------------
def main():
    mode, (ax_dxf, ay_dxf), (ax_w, ay_w), rot_deg = compute_scene_transform()
    th = math.radians(rot_deg)
    ct, st = math.cos(th), math.sin(th)
    surfaces = find_ground_surfaces()

    def dxf_to_ground_pos(xd, yd, z_extra=0.0):
        dx = xd - ax_dxf
        dy = yd - ay_dxf
        xw = ax_w + dx * ct - dy * st
        yw = ay_w + dx * st + dy * ct
        zw = raycast_z(xw, yw, surfaces, fallback_terrain_z(yd)) + z_extra
        return Vector((xw, yw, zw))

    # Nettoyer l'ancienne collection mal alignée puis recréer proprement
    col = reset_collection("10_Simulation_Fouilles_et_Grutage")

    mats = {
        "yellow":     make_mat("Mat_Engin_Jaune",     (0.95, 0.68, 0.04), 0.35, 0.25),
        "orange":     make_mat("Mat_Engin_Orange",    (0.92, 0.38, 0.04), 0.38, 0.20),
        "dark":       make_mat("Mat_Engin_Acier",     (0.14, 0.16, 0.18), 0.48, 0.78),
        "steel_dark": make_mat("Mat_Travee_Levage",   (0.10, 0.12, 0.15), 0.35, 0.85),
        "glass":      make_mat("Mat_Engin_Vitrage",   (0.22, 0.52, 0.72), 0.10, 0.20),
        "white":      make_mat("Mat_Toupie_Blanc",    (0.92, 0.92, 0.92), 0.40, 0.10),
        "red_solid":  make_mat("Mat_Patin_Rouge",     (0.85, 0.08, 0.08), 0.35, 0.10, 1.0, 0.40),
        "alert_red":  make_mat("Mat_Conflit_Rouge",   (0.90, 0.08, 0.08), 0.40, 0.00, 0.34, 0.45),
        "alert_org":  make_mat("Mat_Servitude_Org",   (0.92, 0.48, 0.05), 0.40, 0.00, 0.32, 0.25),
        "alert_grn":  make_mat("Mat_Libre_Vert",      (0.10, 0.62, 0.22), 0.40, 0.00, 0.32, 0.20),
    }

    # 1. Les 15 fosses de fouilles 4,5 x 4,5 m calées exactement sur les 15 appuis P1-P15
    piers = [
        ("P1", 81.83, 27.14, "WARN"), ("P2", 81.83, 36.24, "WARN"), ("P3", 81.50, 48.30, "WARN"),
        ("P4", 81.50, 60.77, "OK"),   ("P5", 81.50, 74.73, "FAIL"), ("P6", 81.50, 84.94, "FAIL"),
        ("P7", 86.63, 89.90, "FAIL"), ("P8", 100.61, 89.52, "FAIL"),("P9", 112.61, 89.22, "FAIL"),
        ("P10",124.60, 88.93, "FAIL"),("P11",136.59, 88.50, "FAIL"),("P12",143.39, 93.10, "FAIL"),
        ("P13",138.70, 98.60, "FAIL"),("P14",129.02, 99.28, "FAIL"),("P15",117.32,100.28, "FAIL"),
    ]
    for pid, px, py, st_hse in piers:
        mat_p = mats["alert_red"] if st_hse == "FAIL" else (mats["alert_org"] if st_hse == "WARN" else mats["alert_grn"])
        pos_f = dxf_to_ground_pos(px, py, z_extra=-0.90)
        add_box(f"Fouille_4m5_{pid}", pos_f, (4.5, 4.5, 2.0), mat_p, col, rot_euler=(0.0, 0.0, th))

    # 2. Pelles hydrauliques 22 T + Toupie béton 32 T alignées et orientées sur la passerelle
    _, t_p1 = build_excavator_3d("Pelle_22T_Talus_42p",   dxf_to_ground_pos(73.5, 34.0),  rot_deg + 15.0,  col, mats)
    _, t_p5 = build_excavator_3d("Pelle_22T_TPC_P5",      dxf_to_ground_pos(74.0, 74.7),  rot_deg + 0.0,   col, mats)
    _, t_u1 = build_excavator_3d("Pelle_22T_RampeU_RGG3", dxf_to_ground_pos(108.0, 92.8), rot_deg - 5.0,   col, mats)
    build_mixer_truck_3d("Toupie_Beton_32T_UDE_30kV",     dxf_to_ground_pos(152.0, 97.5), rot_deg + 165.0, col, mats)

    # 3. Grue mobile 350 T déployée exactement sur G3 (16,9 m à l'ouest de la travée sur la 2x2)
    pos_g3 = dxf_to_ground_pos(65.0, 71.0)
    _, t_crane = build_crane_350t_3d("Grue_350T_Zone_G3", pos_g3, rot_deg, col, mats)

    # 4. Animation (240 frames à 24 fps)
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 240
    scene.render.fps = 24

    for f_num, ang_deg in [(1, -25), (40, 28), (80, -25), (160, 15), (240, -15)]:
        t_p1.rotation_euler = (0, 0, math.radians(ang_deg))
        t_p1.keyframe_insert(data_path="rotation_euler", frame=f_num)
        t_p5.rotation_euler = (0, 0, math.radians(-ang_deg * 0.6))
        t_p5.keyframe_insert(data_path="rotation_euler", frame=f_num)
        t_u1.rotation_euler = (0, 0, math.radians(ang_deg * 0.8))
        t_u1.keyframe_insert(data_path="rotation_euler", frame=f_num)

    # Orientation de la flèche 350 T : 0° local pointe vers +X_dxf = droit sur la travée principale (X=81,5) !
    for f_num, c_deg in [(1, -28), (90, -12), (170, 12), (240, -28)]:
        t_crane.rotation_euler = (0, 0, math.radians(c_deg))
        t_crane.keyframe_insert(data_path="rotation_euler", frame=f_num)

    bpy.context.view_layer.update()
    print("=" * 78)
    print(f"SIMULATION 3D RECALÉE SUR LA PASSERELLE ! Mode détecté : {mode}")
    print(f"  Ancre P5 = ({ax_w:.2f}, {ay_w:.2f}) | Rotation = {rot_deg:.2f}° | Grue G3 = ({pos_g3.x:.1f}, {pos_g3.y:.1f}, {pos_g3.z:.2f})")
    print("  Appuyez sur ESPACE pour lire l'animation (240 frames).")
    print("=" * 78)


if __name__ == "__main__":
    main()
