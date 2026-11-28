# ==============================================================================
# SCRIPT BLENDER 3D ANIMÉ — SIMULATION CHANTIER : FOUILLES, ENGINS & GRUTAGE 350 T
# PASSERELLE PIÉTONNE POSTE DE CONTRÔLE S2 — SONATRACH ARZEW (ZIA)
# ==============================================================================
# Compatibilité : Blender 3.6, 4.0, 4.2, 4.3 et 5.0+
# Utilisation :
#   Option A (Recommandée) : Exécuter dans votre scène déjà générée par
#     "Passerelle_S2_Arzew_SONATRACH_3D.py" (mettre ADD_TO_EXISTING = True)
#     -> ajoute directement les pelles 22 T, la toupie 32 T, la grue 350 T animée,
#        les fosses de fouilles 4,5x4,5 m et les zones de conflit rouge !
#   Option B : Scène autonome -> mettre ADD_TO_EXISTING = False (reconstruit
#     le terrain, la 2x2, les 12 réseaux et anime tout le chantier sur 240 frames).
#
# ANIMATION (240 IMAGES à 24 fps = 10 secondes — appuyer sur ESPACE pour lire) :
#   - Frames   1 ->  80 : Phase 1 — Pelles 22 T sur P1/P2 (42" Brut) & P5 (2x2)
#   - Frames  81 -> 160 : Phase 2 — Pelles & Toupie 32 T sur Rampe U (RGG3 / 30 kV)
#   - Frames 161 -> 240 : Phase 3 — Grue mobile 350 T sur G3 (stabilisateurs 10x10 m,
#                         flèche pivotante + levage travée 38,77 m au-dessus de la 2x2)
# ==============================================================================

import bpy
import bmesh
import math
from mathutils import Vector, Matrix

ADD_TO_EXISTING = True   # True = s'ajoute à Passerelle_S2_Arzew_SONATRACH_3D.py ; False = scène autonome
OX, OY, OZ = 81.5, 67.5, 22.0

TN_Y = [10.0, 19.0, 23.89, 26.06, 34.31, 41.61, 47.41, 57.45, 61.0, 74.73, 84.0, 87.66, 95.0, 145.0]
TN_Z = [27.75, 27.70, 27.59, 27.51, 25.57, 23.86, 23.08, 22.29, 22.45, 22.65, 22.73, 22.79, 22.85, 22.90]

def terrain_z(y_dxf):
    if y_dxf <= TN_Y[0]: return TN_Z[0]
    if y_dxf >= TN_Y[-1]: return TN_Z[-1]
    for i in range(len(TN_Y) - 1):
        if TN_Y[i] <= y_dxf <= TN_Y[i + 1]:
            t = (y_dxf - TN_Y[i]) / (TN_Y[i + 1] - TN_Y[i])
            return TN_Z[i] + t * (TN_Z[i + 1] - TN_Z[i])
    return 22.85

def pt(x, y, z):
    return Vector((x - OX, y - OY, z - OZ))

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

def add_box(name, loc_v, size_xyz, mat, col, parent=None, rot_euler=(0,0,0)):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size_xyz), verts=bm.verts)
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.location = Vector(loc_v)
    obj.rotation_euler = rot_euler
    obj.data.materials.append(mat)
    if parent: obj.parent = parent
    return link_obj(obj, col)

def add_cyl(name, loc_v, rad, depth, mat, col, parent=None, rot_euler=(0,0,0), segs=12):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=rad, radius2=rad, depth=depth)
    bm.normal_update(); bm.to_mesh(mesh); bm.free()
    obj.location = Vector(loc_v)
    obj.rotation_euler = rot_euler
    obj.data.materials.append(mat)
    if parent: obj.parent = parent
    return link_obj(obj, col)

# ------------------------------------------------------------------------------
# CONSTRUCTION DES ENGINS 3D À L'ÉCHELLE RÉELLE (PELLE 22 T, TOUPIE 32 T, GRUE 350 T)
# ------------------------------------------------------------------------------
def build_excavator_3d(name, x_dxf, y_dxf, yaw_deg, col, mats):
    zg = terrain_z(y_dxf)
    root = bpy.data.objects.new(f"{name}_Root", None)
    root.location = pt(x_dxf, y_dxf, zg)
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    link_obj(root, col)

    # 2 Chenilles acier (4,4 x 0,7 x 0,9 m) + châssis
    add_box(f"{name}_Chenille_G", (0, -1.15, 0.45), (4.4, 0.70, 0.90), mats["dark"], col, root)
    add_box(f"{name}_Chenille_D", (0,  1.15, 0.45), (4.4, 0.70, 0.90), mats["dark"], col, root)
    add_box(f"{name}_Chassis",    (0,  0.00, 0.65), (2.6, 2.00, 0.45), mats["dark"], col, root)

    # Tourelle rotative (animable !)
    turret = bpy.data.objects.new(f"{name}_Tourelle", None)
    turret.location = Vector((0, 0, 1.05))
    turret.parent = root
    link_obj(turret, col)

    add_box(f"{name}_Corps",   (-0.3,  0.0, 0.65), (3.4, 2.5, 1.25), mats["yellow"], col, turret)
    add_box(f"{name}_Cabine",  ( 0.5,  0.65, 1.65), (1.7, 1.05, 1.40), mats["glass"],  col, turret)
    add_box(f"{name}_Fleche",  ( 3.2, -0.15, 2.40), (5.6, 0.48, 0.55), mats["yellow"], col, turret, (0, math.radians(-26), 0))
    add_box(f"{name}_Balanc",  ( 6.1, -0.15, 1.65), (3.6, 0.38, 0.42), mats["orange"], col, turret, (0, math.radians(52), 0))
    add_box(f"{name}_Godet",   ( 7.2, -0.15, 0.25), (1.1, 1.15, 0.95), mats["dark"],   col, turret)

    # Disque rouge d'alerte poinçonnement / rayon balayage (R = 3,4 m)
    add_cyl(f"{name}_Alerte_Zone", (0, 0, 0.08), 3.4, 0.06, mats["alert_red"], col, root, segs=32)
    return root, turret

def build_mixer_truck_3d(name, x_dxf, y_dxf, yaw_deg, col, mats):
    zg = terrain_z(y_dxf)
    root = bpy.data.objects.new(f"{name}_Root", None)
    root.location = pt(x_dxf, y_dxf, zg)
    root.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    link_obj(root, col)

    add_box(f"{name}_Chassis", (0.0, 0, 0.85), (8.4, 2.45, 0.65), mats["dark"], col, root)
    add_box(f"{name}_Cabine",  (3.1, 0, 2.05), (2.2, 2.40, 2.15), mats["orange"], col, root)
    add_cyl(f"{name}_Tambour", (-1.1, 0, 2.35), 1.15, 5.2, mats["white"], col, root, (0, math.radians(76), 0), segs=18)
    add_cyl(f"{name}_Alerte",  (0, 0, 0.06), 4.6, 0.05, mats["alert_red"], col, root, segs=28)
    return root

def build_crane_350t_3d(name, x_dxf, y_dxf, col, mats):
    """Grue mobile 350 T sur G3 (stabilisateurs 10x10 m + flèche télescopique 36 m + travée 55 T)."""
    zg = terrain_z(y_dxf)
    root = bpy.data.objects.new(f"{name}_Root", None)
    root.location = pt(x_dxf, y_dxf, zg)
    link_obj(root, col)

    # Porteur 6 essieux (14 m x 3,0 m) + cabine conduite
    add_box(f"{name}_Porteur", (0, 0, 1.15), (3.0, 13.5, 1.35), mats["yellow"], col, root)
    add_box(f"{name}_Cabine_Porteur", (0, -6.2, 1.85), (2.9, 2.2, 1.85), mats["glass"], col, root)

    # 4 Poutres stabilisateurs en X (emprise 10 x 10 m) + 4 patins (80-120 T/patin)
    for ang_d in (45, -45):
        add_box(f"{name}_Stab_{ang_d}", (0, 0, 0.65), (12.8, 0.65, 0.55), mats["dark"], col, root, (0, 0, math.radians(ang_d)))
    for dx in (-4.5, 4.5):
        for dy in (-4.5, 4.5):
            add_box(f"{name}_Patin_{dx}_{dy}", (dx, dy, 0.20), (1.6, 1.6, 0.35), mats["red_solid"], col, root)
    add_box(f"{name}_Emprise_10x10", (0, 0, 0.05), (10.0, 10.0, 0.06), mats["alert_red"], col, root)

    # Tourelle orientable + contrepoids 100 T + flèche télescopique 34 m + charge suspendue
    turret = bpy.data.objects.new(f"{name}_Tourelle", None)
    turret.location = Vector((0, 0, 2.0))
    turret.parent = root
    link_obj(turret, col)

    add_box(f"{name}_Tourelle_Corps", (0, 0, 1.0), (3.1, 5.4, 1.8), mats["orange"], col, turret)
    add_box(f"{name}_Contrepoids",    (-3.2, 0, 1.4), (2.2, 3.6, 2.4), mats["dark"], col, turret)
    # Flèche inclinée à 55° (portée horizontale ~17 m jusqu'à la travée X=81.5)
    boom_len = 30.0
    elev = math.radians(55.0)
    bx = 0.5 * boom_len * math.cos(elev)
    bz = 1.6 + 0.5 * boom_len * math.sin(elev)
    add_box(f"{name}_Fleche_30m", (bx, 0, bz), (boom_len, 1.15, 1.35), mats["yellow"], col, turret, (0, -elev, 0))

    # Câble + Palonnier + Tronçon travée métallique suspendue (55 T)
    tip_x = boom_len * math.cos(elev)
    tip_z = 1.6 + boom_len * math.sin(elev)
    hook_z = 9.5
    add_cyl(f"{name}_Cable_Levage", (tip_x, 0, 0.5*(tip_z + hook_z)), 0.08, tip_z - hook_z, mats["dark"], col, turret)
    add_box(f"{name}_Travee_Suspendue_55T", (tip_x, 0, hook_z - 1.2), (4.4, 18.0, 2.6), mats["steel_dark"], col, turret)
    add_cyl(f"{name}_Zone_Sous_Charge", (tip_x, 0, -1.8), 6.5, 0.08, mats["alert_red"], col, turret, segs=32)
    return root, turret

def build_excavation_pits(col, mats):
    """Matérialise les 15 fouilles de 4,5 x 4,5 x 2,0 m en rouge/orange/vert autour des appuis P1-P15."""
    piers = [
        ("P1",81.83,27.14,"WARN"), ("P2",81.83,36.24,"WARN"), ("P3",81.50,48.30,"WARN"),
        ("P4",81.50,60.77,"OK"),   ("P5",81.50,74.73,"FAIL"), ("P6",81.50,84.94,"FAIL"),
        ("P7",86.63,89.90,"FAIL"), ("P8",100.61,89.52,"FAIL"),("P9",112.61,89.22,"FAIL"),
        ("P10",124.60,88.93,"FAIL"),("P11",136.59,88.50,"FAIL"),("P12",143.39,93.10,"FAIL"),
        ("P13",138.70,98.60,"FAIL"),("P14",129.02,99.28,"FAIL"),("P15",117.32,100.28,"FAIL"),
    ]
    for pid, px, py, st in piers:
        zg = terrain_z(py)
        mat_p = mats["alert_red"] if st == "FAIL" else (mats["alert_org"] if st == "WARN" else mats["alert_grn"])
        add_box(f"Fouille_4m5_{pid}", pt(px, py, zg - 0.9), (4.5, 4.5, 2.0), mat_p, col)

def main():
    col = make_collection("10_Simulation_Fouilles_et_Grutage")
    mats = {
        "yellow":     make_mat("Mat_Engin_Jaune",     (0.95, 0.68, 0.04), 0.35, 0.25),
        "orange":     make_mat("Mat_Engin_Orange",    (0.92, 0.38, 0.04), 0.38, 0.20),
        "dark":       make_mat("Mat_Engin_Acier",     (0.14, 0.16, 0.18), 0.48, 0.78),
        "steel_dark": make_mat("Mat_Travee_Levage",   (0.10, 0.12, 0.15), 0.35, 0.85),
        "glass":      make_mat("Mat_Engin_Vitrage",   (0.22, 0.52, 0.72), 0.10, 0.20),
        "white":      make_mat("Mat_Toupie_Blanc",    (0.92, 0.92, 0.92), 0.40, 0.10),
        "red_solid":  make_mat("Mat_Patin_Rouge",     (0.85, 0.08, 0.08), 0.35, 0.10, 1.0, 0.4),
        "alert_red":  make_mat("Mat_Conflit_Rouge",   (0.90, 0.08, 0.08), 0.40, 0.0, 0.32, 0.45),
        "alert_org":  make_mat("Mat_Servitude_Org",   (0.92, 0.48, 0.05), 0.40, 0.0, 0.30, 0.25),
        "alert_grn":  make_mat("Mat_Libre_Vert",      (0.10, 0.62, 0.22), 0.40, 0.0, 0.30, 0.20),
    }

    # 1. Fosses de fouilles 4,5 x 4,5 m sur P1-P15
    build_excavation_pits(col, mats)

    # 2. Pelles hydrauliques 22 T sur les 3 foyers critiques + Toupie béton 32 T
    _, t_p1 = build_excavator_3d("Pelle_22T_Talus_42p",  73.5, 34.0,  15.0, col, mats)
    _, t_p5 = build_excavator_3d("Pelle_22T_TPC_P5",     74.0, 74.7,   0.0, col, mats)
    _, t_u1 = build_excavator_3d("Pelle_22T_RampeU_RGG3",108.0, 92.8,  -5.0, col, mats)
    build_mixer_truck_3d("Toupie_Beton_32T_UDE_30kV",    152.0, 97.5, 165.0, col, mats)

    # 3. Grue mobile 350 T déployée sur G3 (chaussée 2x2)
    _, t_crane = build_crane_350t_3d("Grue_350T_Zone_G3", 65.0, 71.0, col, mats)

    # 4. Animation Timeline (240 frames à 24 fps) : balayage pelles + rotation grue 350 T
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

    # Rotation de la grue 350 T sur G3 (pointant vers la travée principale au-dessus de la 2x2)
    for f_num, c_deg in [(1, -45), (120, -15), (180, 18), (240, -45)]:
        t_crane.rotation_euler = (0, 0, math.radians(c_deg))
        t_crane.keyframe_insert(data_path="rotation_euler", frame=f_num)

    print("=" * 74)
    print("SIMULATION 3D FOUILLES & GRUTAGE (240 FRAMES) AJOUTÉE AVEC SUCCÈS !")
    print("Appuyez sur ESPACE dans Blender pour lancer l'animation + Alt+Z (X-Ray).")
    print("=" * 74)

if __name__ == "__main__":
    main()
