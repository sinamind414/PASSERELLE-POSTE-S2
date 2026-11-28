# ==============================================================================
# SCRIPT BLENDER 3D (Python / bpy) — PASSERELLE PIÉTONNE POSTE DE CONTRÔLE S2
# SONATRACH — Activité Liquéfaction & Séparation / DRI Arzew (ZIA)
# ==============================================================================
# Compatibilité : Blender 3.6, 4.0, 4.1, 4.2, 4.3+
# Échelle       : 1 unité Blender = 1,00 mètre réel (fond DXF Ind. A 24/11/2026)
#
# MODE D'EMPLOI DANS BLENDER :
#   1. Ouvrir Blender -> onglet "Scripting" (en haut de l'écran).
#   2. Cliquer sur "Open" (Ouvrir) et sélectionner ce fichier .py.
#   3. Cliquer sur le bouton "Run Script" (flèche ▶) ou appuyer sur Alt + P.
#   4. Utiliser l'Outliner (en haut à droite) pour masquer/afficher chaque calque :
#      - 01_Terrain_et_Voirie
#      - 02_Poste_Controle_S2
#      - 03_Passerelle_Structure (Galerie 25m + Travée 38.77m + Auvent orange + Rampe U)
#      - 04_Piliers_et_Semelles_P1_P15 (15 appuis exacts + codes couleur HSE)
#      - 05_Reseaux_Enterres_et_HT (42" Brut, Gaz RGG3, UDE RIZ, HTA 30kV, BT, FO, HT 60/220kV)
#      - 06_Zones_Grutage_G1_G6 (6 emprises 10x10m + rayon indicatif R=26m)
#      - 07_Convoi_et_Gabarit_14m (Chaudière GNL + enveloppe choc 14,00 m)
#      - 08_Eclairage_et_Cameras (3 caméras préréglées + Soleil)
#   5. Astuce : Passer le terrain en transparence ou activer X-Ray (Alt+Z) pour
#      visualiser en 3D les collisions entre les semelles P1–P15 et les réseaux !
# ==============================================================================

import bpy
import bmesh
import math
from mathutils import Vector, Matrix

# ------------------------------------------------------------------------------
# PARAMÈTRES GLOBAUX & ORIGINE
# ------------------------------------------------------------------------------
CLEAR_SCENE = True          # Mettre False si vous importez dans une scène existante
CENTER_SCENE = True         # Recentre la scène autour de (0, 0, 0) pour un confort optimal
OX, OY, OZ = (81.5, 67.5, 22.0) if CENTER_SCENE else (0.0, 0.0, 0.0)


def pt(x, y, z):
    """Convertit des coordonnées métriques DXF (X, Y, Z) vers le repère Blender."""
    return Vector((x - OX, y - OY, z - OZ))


# Profil topographique exact le long de l'axe Y (levé contradictoire / DXF)
TN_Y = [10.0, 19.0, 23.89, 26.06, 34.31, 41.61, 47.41, 57.45, 61.0, 74.73, 84.0, 87.66, 95.0, 145.0]
TN_Z = [27.75, 27.70, 27.59, 27.51, 25.57, 23.86, 23.08, 22.29, 22.45, 22.65, 22.73, 22.79, 22.85, 22.90]


def terrain_z(y_dxf):
    """Interpolation linéaire exacte de l'altitude Z du terrain naturel selon Y."""
    if y_dxf <= TN_Y[0]:
        return TN_Z[0]
    if y_dxf >= TN_Y[-1]:
        return TN_Z[-1]
    for i in range(len(TN_Y) - 1):
        if TN_Y[i] <= y_dxf <= TN_Y[i + 1]:
            t = (y_dxf - TN_Y[i]) / (TN_Y[i + 1] - TN_Y[i])
            return TN_Z[i] + t * (TN_Z[i + 1] - TN_Z[i])
    return 22.85


# ------------------------------------------------------------------------------
# UTILITAIRES BLENDER (COLLECTIONS, MATÉRIAUX, PRIMITIVES PROPRES)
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
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def make_mat(name, rgba, roughness=0.5, metallic=0.0, alpha=1.0, emission=0.0):
    """Crée un matériau Principled BSDF compatible Blender 3.6 et 4.x."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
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
            em_col_key = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
            if em_col_key in bsdf.inputs:
                bsdf.inputs[em_col_key].default_value = (rgba[0], rgba[1], rgba[2], 1.0)
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission
    if alpha < 1.0 and hasattr(mat, "blend_method"):
        mat.blend_method = 'BLEND'
    mat.diffuse_color = (rgba[0], rgba[1], rgba[2], alpha)
    return mat


def add_box(name, center_dxf, size_xyz, mat, col, rot_z=0.0):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size_xyz), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = pt(*center_dxf)
    obj.rotation_euler = (0.0, 0.0, rot_z)
    obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_beam(name, p1_dxf, p2_dxf, radius, mat, col, sides=8):
    """Crée un profilé/tube cylindrique entre deux points 3D exacts."""
    v1 = pt(*p1_dxf)
    v2 = pt(*p2_dxf)
    diff = v2 - v1
    length = diff.length
    if length < 1e-4:
        return None
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=sides,
        radius1=radius, radius2=radius, depth=length
    )
    bm.to_mesh(mesh)
    bm.free()
    obj.location = (v1 + v2) * 0.5
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(diff.normalized())
    obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_pipe_curve(name, pts_dxf, radius, mat, col, bevel_res=6):
    """Crée une conduite ou un câble 3D continu (courbe Bézier/Poly avec épaisseur)."""
    curve_data = bpy.data.curves.new(name=name, type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = bevel_res
    curve_data.fill_mode = 'FULL'
    spline = curve_data.splines.new('POLY')
    spline.points.add(len(pts_dxf) - 1)
    for i, (x, y, z) in enumerate(pts_dxf):
        v = pt(x, y, z)
        spline.points[i].co = (v.x, v.y, v.z, 1.0)
    obj = bpy.data.objects.new(name, curve_data)
    obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_3d_label(name, text_str, pos_dxf, size, mat, col, rot_euler=(math.radians(90), 0, 0)):
    font_curve = bpy.data.curves.new(type="FONT", name=name)
    font_curve.body = text_str
    font_curve.size = size
    font_curve.align_x = 'CENTER'
    font_curve.align_y = 'CENTER'
    font_curve.extrude = size * 0.04
    obj = bpy.data.objects.new(name, font_curve)
    obj.location = pt(*pos_dxf)
    obj.rotation_euler = rot_euler
    obj.data.materials.append(mat)
    return link_obj(obj, col)


# ------------------------------------------------------------------------------
# 1. TERRAIN NATUREL (TALUS 20,2 %), DOUBLE VOIE 2x2 ET VOIE FERRÉE (CHF)
# ------------------------------------------------------------------------------
def build_terrain_and_roads(col, mats):
    # Maillage du terrain naturel (X de 15 à 170 m, Y de 10 à 142 m)
    xs = [15.0 + i * 5.0 for i in range(32)]
    ys = [10.0, 19.0, 23.89, 26.06, 30.0, 34.31, 38.0, 41.61, 47.41, 51.5,
          57.45, 61.0, 73.66, 74.73, 75.80, 84.11, 87.66, 95.0, 110.0, 125.0, 142.0]

    mesh = bpy.data.meshes.new("Terrain_Naturel_ZIA_Arzew")
    obj = bpy.data.objects.new("Terrain_Naturel_ZIA_Arzew", mesh)
    bm = bmesh.new()
    grid = []
    for y in ys:
        z = terrain_z(y)
        row = []
        for x in xs:
            v = bm.verts.new(pt(x, y, z))
            row.append(v)
        grid.append(row)
    for r in range(len(ys) - 1):
        for c in range(len(xs) - 1):
            bm.faces.new((grid[r][c], grid[r][c+1], grid[r+1][c+1], grid[r+1][c]))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mats["terrain"])
    link_obj(obj, col)

    # Chaussée Sud-Ouest (largeur exacte 12,66 m : Y = 61,00 à 73,66 m)
    add_box("Chaussee_2x2_SO_12m66", (92.5, 67.33, 22.58), (155.0, 12.66, 0.16), mats["asphalt"], col)
    # Terre-plein central (TPC : Y = 73,66 à 75,80 m)
    add_box("Terre_Plein_Central_TPC", (92.5, 74.73, 22.74), (155.0, 2.14, 0.28), mats["tpc"], col)
    # Chaussée Nord-Est (largeur exacte 8,31 m : Y = 75,80 à 84,11 m)
    add_box("Chaussee_2x2_NE_8m31", (92.5, 79.95, 22.70), (155.0, 8.31, 0.16), mats["asphalt"], col)

    # Marquages routiers (lignes axiales discontinues + passage piéton existant)
    for x_dash in range(22, 165, 8):
        add_box(f"Ligne_SO_{x_dash}", (x_dash, 67.33, 22.67), (3.6, 0.18, 0.02), mats["white"], col)
        add_box(f"Ligne_NE_{x_dash}", (x_dash, 79.95, 22.79), (3.6, 0.18, 0.02), mats["white"], col)

    # Passage piéton actuel au sol (référence E0 devant S2)
    for k in range(6):
        add_box(f"Zebra_SO_{k}", (81.5, 62.5 + k * 1.9, 22.67), (3.5, 0.75, 0.02), mats["white"], col)
        if k < 4:
            add_box(f"Zebra_NE_{k}", (81.5, 77.2 + k * 1.85, 22.79), (3.5, 0.75, 0.02), mats["white"], col)

    # Voie ferrée industrielle (CHF.1–8 à Y = 51,50 m)
    z_rail = terrain_z(51.50) + 0.08
    add_box("Ballast_Voie_Ferree_CHF", (92.5, 51.50, z_rail - 0.05), (155.0, 3.0, 0.14), mats["ballast"], col)
    add_box("Rail_CHF_Sud", (92.5, 50.78, z_rail + 0.08), (155.0, 0.10, 0.14), mats["steel_dark"], col)
    add_box("Rail_CHF_Nord", (92.5, 52.22, z_rail + 0.08), (155.0, 0.10, 0.14), mats["steel_dark"], col)
    for x_sl in range(20, 166, 2):
        add_box(f"Traverse_CHF_{x_sl}", (x_sl, 51.50, z_rail), (0.28, 2.4, 0.10), mats["concrete"], col)


# ------------------------------------------------------------------------------
# 2. POSTE DE CONTRÔLE S2 (BÂTIMENT + MUR DE SOUTÈNEMENT)
# ------------------------------------------------------------------------------
def build_poste_s2(col, mats):
    # Mur de soutènement / plateforme S2 (+27,51 m)
    add_box("Plateforme_Soutien_S2", (81.5, 19.0, 26.0), (24.0, 10.0, 3.02), mats["concrete"], col)
    # Bâtiment Poste de Contrôle S2
    add_box("Batiment_Poste_Controle_S2", (81.5, 18.2, 29.8), (18.0, 7.6, 4.6), mats["s2_wall"], col)
    add_box("Acrotere_Poste_S2", (81.5, 18.2, 32.35), (18.4, 8.0, 0.50), mats["concrete"], col)
    # Baies / Portes façade Nord
    for x_w in (75.5, 78.5, 81.5, 84.5, 87.5):
        add_box(f"Baie_S2_{x_w}", (x_w, 22.02, 29.3), (1.7, 0.15, 2.8), mats["glass"], col)
    # Enseigne 3D "POSTE CONTRÔLE S2"
    add_3d_label("Label_Poste_S2", "POSTE CONTRÔLE S2 (+27,51 m)", (81.5, 22.25, 31.45), 0.75, mats["org_deep"], col)


# ------------------------------------------------------------------------------
# 3. STRUCTURE MÉTALLIQUE DE LA PASSERELLE (GALERIE + TRAVÉE + AUVENT + RAMPE U)
# ------------------------------------------------------------------------------
def build_truss_segment(name_prefix, p_start, p_end, width, height, n_bays, mat_steel, mat_deck, col):
    """Construit un tronçon de passerelle en treillis métallique complet (dalle + membrures + diagonales)."""
    ps = Vector(p_start)
    pe = Vector(p_end)
    axis = pe - ps
    L = axis.length
    u = axis.normalized()
    # Vecteur latéral horizontal perpendiculaire à l'axe
    side = Vector((-u.y, u.x, 0.0)).normalized()
    up = Vector((0.0, 0.0, 1.0))

    # Dalle / Tablier continu
    mesh = bpy.data.meshes.new(f"{name_prefix}_Tablier")
    obj = bpy.data.objects.new(f"{name_prefix}_Tablier", mesh)
    bm = bmesh.new()
    hw = width * 0.5
    thick = 0.45
    corners_s = [
        pt(*(ps - side * hw - up * thick)),
        pt(*(ps + side * hw - up * thick)),
        pt(*(ps + side * hw)),
        pt(*(ps - side * hw)),
    ]
    corners_e = [
        pt(*(pe - side * hw - up * thick)),
        pt(*(pe + side * hw - up * thick)),
        pt(*(pe + side * hw)),
        pt(*(pe - side * hw)),
    ]
    vs = [bm.verts.new(c) for c in corners_s]
    ve = [bm.verts.new(c) for c in corners_e]
    bm.faces.new((vs[0], vs[3], vs[2], vs[1]))
    bm.faces.new((ve[0], ve[1], ve[2], ve[3]))
    for k in range(4):
        kn = (k + 1) % 4
        bm.faces.new((vs[k], vs[kn], ve[kn], ve[k]))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat_deck)
    link_obj(obj, col)

    # Treillis métallique gauche et droit (membrures + montants + diagonales Warren)
    truss_mesh = bpy.data.meshes.new(f"{name_prefix}_Treillis")
    truss_obj = bpy.data.objects.new(f"{name_prefix}_Treillis", truss_mesh)
    bm_t = bmesh.new()

    def add_strut(vA, vB, r=0.075):
        d = vB - vA
        ln = d.length
        if ln < 1e-4:
            return
        ret = bmesh.ops.create_cone(
            bm_t, cap_ends=True, cap_tris=False, segments=6,
            radius1=r, radius2=r, depth=ln
        )
        rot_m = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        mat_x = Matrix.Translation((vA + vB) * 0.5) @ rot_m
        bmesh.ops.transform(bm_t, matrix=mat_x, verts=ret["verts"])

    for sgn in (-1.0, 1.0):
        off = side * (hw * sgn)
        pts_bot = [pt(*(ps + axis * (i / n_bays) + off)) for i in range(n_bays + 1)]
        pts_top = [pt(*(ps + axis * (i / n_bays) + off + up * height)) for i in range(n_bays + 1)]
        # Membrures inférieures et supérieures continues
        add_strut(pts_bot[0], pts_bot[-1], r=0.11)
        add_strut(pts_top[0], pts_top[-1], r=0.11)
        for i in range(n_bays + 1):
            add_strut(pts_bot[i], pts_top[i], r=0.07)
            if i < n_bays:
                if i % 2 == 0:
                    add_strut(pts_bot[i], pts_top[i + 1], r=0.065)
                else:
                    add_strut(pts_top[i], pts_bot[i + 1], r=0.065)

    # Entretoises supérieures transversales
    for i in range(0, n_bays + 1, 2):
        pL = pt(*(ps + axis * (i / n_bays) - side * hw + up * height))
        pR = pt(*(ps + axis * (i / n_bays) + side * hw + up * height))
        add_strut(pL, pR, r=0.07)

    bm_t.normal_update()
    bm_t.to_mesh(truss_mesh)
    bm_t.free()
    truss_obj.data.materials.append(mat_steel)
    link_obj(truss_obj, col)


def build_wavy_canopy(col, mat_orange):
    """Auvent ondulé orange SONATRACH au-dessus de la travée principale (38,77 m)."""
    mesh = bpy.data.meshes.new("Auvent_Ondule_SONATRACH")
    obj = bpy.data.objects.new("Auvent_Ondule_SONATRACH", mesh)
    bm = bmesh.new()
    ny = 48
    y_start, y_end = 47.8, 90.2
    hw = 2.75
    z_base = 30.25
    thick = 0.22

    top_rows, bot_rows = [], []
    for i in range(ny + 1):
        t = i / ny
        y = y_start + t * (y_end - y_start)
        wave = 0.65 * math.sin(t * 3.0 * 2.0 * math.pi)
        z = z_base + wave
        vTL = bm.verts.new(pt(81.5 - hw, y, z + thick))
        vTR = bm.verts.new(pt(81.5 + hw, y, z + thick))
        vBL = bm.verts.new(pt(81.5 - hw, y, z))
        vBR = bm.verts.new(pt(81.5 + hw, y, z))
        top_rows.append((vTL, vTR))
        bot_rows.append((vBL, vBR))

    for i in range(ny):
        bm.faces.new((top_rows[i][0], top_rows[i][1], top_rows[i+1][1], top_rows[i+1][0]))
        bm.faces.new((bot_rows[i][0], bot_rows[i+1][0], bot_rows[i+1][1], bot_rows[i][1]))
        bm.faces.new((bot_rows[i][0], top_rows[i][0], top_rows[i+1][0], bot_rows[i+1][0]))
        bm.faces.new((top_rows[i][1], bot_rows[i][1], bot_rows[i+1][1], top_rows[i+1][1]))
    bm.faces.new((bot_rows[0][0], bot_rows[0][1], top_rows[0][1], top_rows[0][0]))
    bm.faces.new((bot_rows[-1][0], top_rows[-1][0], top_rows[-1][1], bot_rows[-1][1]))

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat_orange)
    link_obj(obj, col)


def build_uramp_turn(col, mats):
    """Demi-tour 180° en courbe à l'Est de la Rampe en U (autour de P12)."""
    n_seg = 16
    cx, cy = 138.0, 93.75
    r_mid = 5.25
    hw = 1.65
    z_start, z_end = 25.10, 24.35
    h_truss = 2.15
    thick = 0.40

    mesh = bpy.data.meshes.new("Rampe_U_DemiTour_180_Tablier")
    obj = bpy.data.objects.new("Rampe_U_DemiTour_180_Tablier", mesh)
    bm = bmesh.new()

    rings = []
    for i in range(n_seg + 1):
        t = i / n_seg
        ang = -math.pi * 0.5 + t * math.pi  # -90° (Sud) -> 0° (Est / P12) -> +90° (Nord)
        z = z_start + t * (z_end - z_start)
        ca, sa = math.cos(ang), math.sin(ang)
        p_in_b  = pt(cx + (r_mid - hw) * ca, cy + (r_mid - hw) * sa, z - thick)
        p_out_b = pt(cx + (r_mid + hw) * ca, cy + (r_mid + hw) * sa, z - thick)
        p_out_t = pt(cx + (r_mid + hw) * ca, cy + (r_mid + hw) * sa, z)
        p_in_t  = pt(cx + (r_mid - hw) * ca, cy + (r_mid - hw) * sa, z)
        rings.append([bm.verts.new(p) for p in (p_in_b, p_out_b, p_out_t, p_in_t)])

    for i in range(n_seg):
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new((rings[i][k], rings[i][kn], rings[i+1][kn], rings[i+1][k]))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mats["deck"])
    link_obj(obj, col)

    # Garde-corps / treillis courbé du demi-tour
    t_mesh = bpy.data.meshes.new("Rampe_U_DemiTour_180_Treillis")
    t_obj = bpy.data.objects.new("Rampe_U_DemiTour_180_Treillis", t_mesh)
    bm_t = bmesh.new()

    def strut(vA, vB, r=0.07):
        d = vB - vA
        if d.length < 1e-4:
            return
        ret = bmesh.ops.create_cone(bm_t, cap_ends=True, segments=6, radius1=r, radius2=r, depth=d.length)
        rot_m = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.transform(bm_t, matrix=Matrix.Translation((vA + vB) * 0.5) @ rot_m, verts=ret["verts"])

    for rad_side in (r_mid - hw, r_mid + hw):
        pts_b, pts_t = [], []
        for i in range(n_seg + 1):
            t = i / n_seg
            ang = -math.pi * 0.5 + t * math.pi
            z = z_start + t * (z_end - z_start)
            pts_b.append(pt(cx + rad_side * math.cos(ang), cy + rad_side * math.sin(ang), z))
            pts_t.append(pt(cx + rad_side * math.cos(ang), cy + rad_side * math.sin(ang), z + h_truss))
        for i in range(n_seg + 1):
            strut(pts_b[i], pts_t[i], 0.065)
            if i < n_seg:
                strut(pts_b[i], pts_b[i + 1], 0.095)
                strut(pts_t[i], pts_t[i + 1], 0.095)
                strut(pts_b[i], pts_t[i + 1], 0.055)

    bm_t.normal_update()
    bm_t.to_mesh(t_mesh)
    bm_t.free()
    t_obj.data.materials.append(mats["steel"])
    link_obj(t_obj, col)


def build_bridge_structure(col, mats):
    # 1. Galerie de départ Poste S2 (25,00 m : Y = 23,11 -> 48,11 m)
    build_truss_segment("01_Galerie_Depart_S2_25m", (81.5, 23.11, 27.55), (81.5, 48.11, 27.55),
                        width=3.6, height=2.55, n_bays=12, mat_steel=mats["steel"], mat_deck=mats["deck"], col=col)

    # 2. Travée principale au-dessus de la 2x2 voies (38,77 m : Y = 48,11 -> 86,88 m)
    build_truss_segment("02_Travee_Principale_38m77", (81.5, 48.11, 27.55), (81.5, 89.90, 27.55),
                        width=4.4, height=2.75, n_bays=18, mat_steel=mats["steel_dark"], mat_deck=mats["deck"], col=col)

    # 3. Auvent ondulé orange SONATRACH
    build_wavy_canopy(col, mats["org_sonatrach"])

    # 4. Rampe en U — Branche Sud descendante (X = 83,5 -> 138,0 ; Y ≈ 89,9 -> 88,5 ; Z = 27,55 -> 25,10 m)
    build_truss_segment("03_Rampe_U_Branche_Sud", (83.5, 89.90, 27.55), (138.0, 88.50, 25.10),
                        width=3.3, height=2.15, n_bays=20, mat_steel=mats["steel"], mat_deck=mats["deck"], col=col)

    # 5. Rampe en U — Demi-tour 180° Est (autour de P12)
    build_uramp_turn(col, mats)

    # 6. Rampe en U — Branche Nord descendante vers le sol (X = 138,0 -> 114,5 ; Y = 99,0 -> 100,4 ; Z = 24,35 -> 22,95 m)
    build_truss_segment("04_Rampe_U_Branche_Nord", (138.0, 99.00, 24.35), (114.5, 100.45, 22.95),
                        width=3.3, height=2.15, n_bays=10, mat_steel=mats["steel"], mat_deck=mats["deck"], col=col)

    # 7. Bloc Ascenseur DXF (calque A-EQPM : 1,2 m x 3,0 m à 0,65 m du 30 kV — à clarifier)
    add_box("Bloc_Ascenseur_DXF_A_EQPM", (126.90, 100.42, 25.60), (3.0, 1.4, 5.5), mats["elevator"], col)
    add_3d_label("Label_Ascenseur", "ASCENSEUR (0,65m du 30kV)", (126.90, 100.42, 29.0), 0.75, mats["purple"], col)


# ------------------------------------------------------------------------------
# 4. LES 15 PILIERS ET SEMELLES ENTERRÉES (P1 À P15 — COORDONNÉES DXF EXACTES)
# ------------------------------------------------------------------------------
def uramp_deck_z(px, py):
    """Altitude du dessous du tablier au droit des appuis de la Rampe en U."""
    if py < 91.5:  # Branche Sud (X: 83.5 -> 138.0)
        t = max(0.0, min(1.0, (px - 83.5) / (138.0 - 83.5)))
        return 27.10 - t * (27.10 - 24.70)
    elif px > 140.0:  # Demi-tour P12
        return 24.35
    else:  # Branche Nord (X: 138.0 -> 114.5)
        t = max(0.0, min(1.0, (138.0 - px) / (138.0 - 114.5)))
        return 23.95 - t * (23.95 - 22.85)


def build_piers_and_footings(col, mats):
    # (Code, X_dxf, Y_dxf, statut_hse, footing_w, footing_d, is_double_pier)
    piers = [
        ("P01_Proximite_42p",   81.83,  27.14, "WARN", 2.8, 2.0, False),
        ("P02_Talus_42p",       81.83,  36.24, "WARN", 2.8, 2.0, False),
        ("P03_Voie_Ferree_CHF", 81.50,  48.30, "WARN", 3.2, 2.2, True),
        ("P04_Seule_Libre",     81.50,  60.77, "OK",   3.2, 2.2, True),
        ("P05_Collision_BT_TPC",81.50,  74.73, "FAIL", 3.6, 2.2, True),
        ("P06_Collision_30kV",  81.50,  84.94, "FAIL", 3.6, 2.2, True),
        ("P07_Collision_RGG3",  86.63,  89.90, "FAIL", 2.9, 1.9, False),
        ("P08_Collision_RGG3", 100.61,  89.52, "FAIL", 2.9, 1.9, False),
        ("P09_Collision_RGG3_4cm", 112.61, 89.22, "FAIL", 2.9, 1.9, False),
        ("P10_Collision_RGG3", 124.60,  88.93, "FAIL", 2.9, 1.9, False),
        ("P11_Collision_RGG3", 136.59,  88.50, "FAIL", 2.9, 1.9, False),
        ("P12_Collision_UDE",  143.39,  93.10, "FAIL", 2.9, 1.9, False),
        ("P13_Collision_30kV", 138.70,  98.60, "FAIL", 2.9, 1.9, False),
        ("P14_Collision_30kV", 129.02,  99.28, "FAIL", 2.9, 1.9, False),
        ("P15_Collision_30kV", 117.32, 100.28, "FAIL", 2.9, 1.9, False),
    ]

    for code, px, py, status, fw, fd, is_double in piers:
        zg = terrain_z(py)
        z_top = 27.15 if py <= 86.0 else uramp_deck_z(px, py)
        z_foot = zg - fd

        mat_foot = mats["hse_red"] if status == "FAIL" else (mats["hse_orange"] if status == "WARN" else mats["hse_green"])
        # Semelle béton armé souterraine (colorée selon statut HSE pour lecture X-Ray)
        add_box(f"Semelle_{code}", (px, py, z_foot + 0.35), (fw, fw, 0.70), mat_foot, col)

        # Fût(s) de pilier(s) jusqu'au tablier
        if is_double:
            # Double palée métallique/béton (comme P3, P4, P5, P6 sur le rendu 3D)
            for sgn, tag in ((-1.0, "G"), (1.0, "D")):
                add_beam(f"Pilier_{code}_{tag}", (px + sgn * 1.35, py, z_foot + 0.65),
                         (px + sgn * 1.95, py, z_top), radius=0.32, mat=mats["steel_dark"], col=col, sides=12)
            # Chevêtre / traverse en tête
            add_box(f"Chevetre_{code}", (px, py, z_top - 0.15), (4.4, 0.75, 0.45), mats["steel_dark"], col)
        else:
            # Pilier simple béton/acier
            h_col = max(0.6, z_top - (z_foot + 0.65))
            add_beam(f"Pilier_{code}", (px, py, z_foot + 0.65), (px, py, z_foot + 0.65 + h_col),
                     radius=0.35, mat=mats["concrete"], col=col, sides=12)

        # Repère texte 3D au-dessus de la semelle (P1..P15)
        short = code.split("_")[0]
        add_3d_label(f"Tag_{short}", short, (px, py - 1.2, zg + 0.8), 0.75, mat_foot, col)


# ------------------------------------------------------------------------------
# 5. LES 12 RÉSEAUX ENTERRÉS (PROFONDEUR SCHÉMATIQUE) & LIGNE HT 60/220 kV
# ------------------------------------------------------------------------------
def build_networks(col, mats):
    # Profondeur schématique illustrative (-1,3 à -1,7 m ; rappel : Z=0 dans le DXF)
    def underground_line(pts_xy, depth):
        return [(x, y, terrain_z(y) - depth) for (x, y) in pts_xy]

    # 1. Conduite Hydrocarbures 42" Brut (HY-42P-BRUT_SPM — Ø 1,07 m)
    pts_42 = [(18, 36.5), (45, 33.8), (65, 32.2), (81.5, 31.15), (98, 33.0), (125, 42.0), (150, 56.0), (168, 72.0)]
    add_pipe_curve("Reseau_01_Hydrocarbures_42_Pouces_BRUT", underground_line(pts_42, 1.50), 0.535, mats["pipe_42"], col)

    # 2. Conduite Gaz (PROJET RÉHABILITATION RGG3 — passe à 4 cm de P9 !)
    pts_rgg3 = [(18, 97.5), (45, 95.0), (65, 93.2), (86.6, 91.05), (100.6, 90.02),
                (112.6, 89.26), (124.6, 89.52), (136.6, 89.50), (168, 86.5)]
    add_pipe_curve("Reseau_02_Gaz_RGG3", underground_line(pts_rgg3, 1.55), 0.30, mats["pipe_gas"], col)

    # 3. Double conduite Eau Industrielle (EAU - UDE RIZ — croise P12 et G5)
    pts_ude1 = [(18, 108.0), (65, 97.0), (106, 94.5), (143.4, 93.93), (168, 91.0)]
    pts_ude2 = [(18, 109.4), (65, 98.4), (106, 95.9), (143.4, 95.33), (168, 92.4)]
    add_pipe_curve("Reseau_03a_Eau_Industrielle_UDE_RIZ", underground_line(pts_ude1, 1.45), 0.25, mats["pipe_water"], col)
    add_pipe_curve("Reseau_03b_Eau_Industrielle_UDE_RIZ", underground_line(pts_ude2, 1.45), 0.25, mats["pipe_water"], col)

    # 4. Câbles électriques HTA 30 kV (Nord Rive NE sous P13-P15 & Sud près P6)
    pts_30a = [(18, 91.5), (65, 88.2), (81.5, 86.13), (110, 84.5), (168, 81.5)]
    pts_30b = [(18, 113.0), (65, 104.5), (117.3, 100.95), (129.0, 99.50), (138.7, 98.80), (168, 95.5)]
    add_pipe_curve("Reseau_04a_HTA_30kV_Sud", underground_line(pts_30a, 1.15), 0.14, mats["purple"], col)
    add_pipe_curve("Reseau_04b_HTA_30kV_Nord_P13_P15", underground_line(pts_30b, 1.15), 0.14, mats["purple"], col)

    # 5. Câbles Basse Tension BT (sous TPC à 0,35 m de P5)
    pts_bt = [(18, 79.0), (65, 76.0), (81.5, 75.08), (120, 72.5), (168, 69.0)]
    add_pipe_curve("Reseau_05_Cables_BT_TPC", underground_line(pts_bt, 1.00), 0.11, mats["violet"], col)

    # 6. Conduite Eau EAU-DRE (Talus S2 + Nord)
    pts_dre = [(18, 46.5), (65, 42.8), (81.5, 41.76), (110, 39.5), (168, 36.0)]
    add_pipe_curve("Reseau_06_Eau_DRE", underground_line(pts_dre, 1.40), 0.18, mats["cyan"], col)

    # 7. Fibre Optique (nappe active Rive NE — 0,1 m de G4)
    pts_fo = [(18, 93.0), (65, 90.0), (81.5, 86.90), (120, 85.2), (168, 82.5)]
    add_pipe_curve("Reseau_07_Fibre_Optique", underground_line(pts_fo, 0.90), 0.09, mats["hse_green"], col)

    # 8. Ligne aérienne Haute Tension HT 60/220 kV GRTE (au-dessus de G6 !)
    z_gnd = terrain_z(118.5)
    pylon_xs = [35.0, 106.0, 162.0]
    pylon_ys = [127.0, 118.5, 111.5]
    h_pylon = 18.5
    for idx, (px, py) in enumerate(zip(pylon_xs, pylon_ys)):
        # Pylône métallique simplifié
        add_beam(f"Pylone_HT_GRTE_{idx+1}", (px, py, z_gnd), (px, py, z_gnd + h_pylon), 0.45, mats["steel_dark"], col, sides=4)
        add_box(f"Bras_HT_Sup_{idx+1}", (px, py, z_gnd + h_pylon - 1.5), (0.4, 7.2, 0.35), mats["steel_dark"], col)
        add_box(f"Bras_HT_Inf_{idx+1}", (px, py, z_gnd + h_pylon - 4.5), (0.4, 8.6, 0.35), mats["steel_dark"], col)

    # 3 conducteurs aériens avec flèche caténaire
    for dy_off, dz_off, phase in ((-3.4, -1.7, "A"), (0.0, -4.7, "B"), (3.4, -1.7, "C")):
        cable_pts = []
        for s in range(len(pylon_xs) - 1):
            xA, yA = pylon_xs[s], pylon_ys[s] + dy_off
            xB, yB = pylon_xs[s + 1], pylon_ys[s + 1] + dy_off
            for k in range(13):
                t = k / 12.0
                sag = 2.6 * 4.0 * t * (1.0 - t)
                cable_pts.append((xA + t * (xB - xA), yA + t * (yB - yA), z_gnd + h_pylon + dz_off - sag))
        add_pipe_curve(f"Ligne_Aerienne_HT_60_220kV_Phase_{phase}", cable_pts, 0.08, mats["magenta_glow"], col, bevel_res=4)


# ------------------------------------------------------------------------------
# 6. LES 6 ZONES DE GRUTAGE G1–G6 (EMPRISES 10x10 m + RAYON R = 26 m)
# ------------------------------------------------------------------------------
def build_crane_zones(col, mats):
    zones = [
        ("G1_Talus_Ouest_42p",  65.0,  38.0),
        ("G2_Talus_Est_42p",    98.0,  40.0),
        ("G3_Chaussee_2x2",     65.0,  71.0),
        ("G4_Placette_RGG3",    65.0,  94.0),
        ("G5_Emprise_Rampe_U", 106.0,  94.5),
        ("G6_Parking_HT_220kV",106.0, 118.5),
    ]
    for name, cx, cy in zones:
        zg = terrain_z(cy) + 0.14
        # Emprise stabilisateurs 10 x 10 m (translucide rouge)
        add_box(f"Zone_Grue_{name}", (cx, cy, zg), (10.0, 10.0, 0.08), mats["crane_zone"], col)
        # 4 patins stabilisateurs aux coins (80–120 T/patin)
        for dx in (-4.4, 4.4):
            for dy in (-4.4, 4.4):
                add_box(f"Patin_{name}_{dx}_{dy}", (cx + dx, cy + dy, zg + 0.12), (1.4, 1.4, 0.22), mats["hse_red"], col)
        short = name.split("_")[0]
        add_3d_label(f"Label_{short}", short, (cx, cy, zg + 1.2), 1.8, mats["hse_red"], col)

    # Cercle indicatif de portée R = 26 m centré sur la travée principale (81.5, 67.5)
    c_pts = []
    for k in range(65):
        ang = (k / 64.0) * 2.0 * math.pi
        xc = 81.5 + 26.0 * math.cos(ang)
        yc = 67.5 + 26.0 * math.sin(ang)
        c_pts.append((xc, yc, terrain_z(yc) + 0.22))
    add_pipe_curve("Cercle_Indicatif_Portee_R26m", c_pts, 0.14, mats["org_deep"], col, bevel_res=4)


# ------------------------------------------------------------------------------
# 7. CONVOI EXCEPTIONNEL (CHAUDIÈRE GNL) & ENVELOPPE GABARIT 14,00 m
# ------------------------------------------------------------------------------
def build_heavy_convoy_and_14m_gauge(col, mats):
    z_road = 22.66
    y_lane = 67.33  # Sur la chaussée 2x2 SO (se dirigeant vers la passerelle)

    # Enveloppe rouge translucide du gabarit convois 14,00 m (montre le choc de 9,4 m avec la passerelle !)
    add_box("Gabarit_Convoi_14m_CONFLIT_VERTICAL", (81.5, y_lane, z_road + 7.0), (14.0, 7.5, 14.0), mats["gauge_14m"], col)
    add_3d_label("Label_Gabarit_14m", "GABARIT CONVOIS 14,00 m (ÉCART ~9,4 m)", (81.5, y_lane - 4.2, z_road + 14.8), 1.15, mats["hse_red"], col)

    # Tracteur routier lourd orange SONATRACH
    add_box("Tracteur_Lourd_Cabine", (69.0, y_lane, z_road + 2.1), (4.6, 2.8, 3.4), mats["org_sonatrach"], col)
    add_box("Tracteur_Lourd_Capot", (72.2, y_lane, z_road + 1.4), (2.2, 2.6, 1.9), mats["org_sonatrach"], col)
    # Remorque modulaire multi-essieux (SPMT)
    add_box("Remorque_SPMT_Plateau", (57.5, y_lane, z_road + 1.1), (18.0, 3.4, 0.8), mats["steel_dark"], col)
    # Chaudière / Colonne GNL (Ø 4,8 m x 15 m)
    add_beam("Chaudiere_GNL_Colis_Lourd", (50.5, y_lane, z_road + 3.9), (65.0, y_lane, z_road + 3.9),
             radius=2.3, mat=mats["vessel_metal"], col=col, sides=24)


# ------------------------------------------------------------------------------
# 8. ÉCLAIRAGE SOLEIL & 3 CAMÉRAS PRÉRÉGLÉES
# ------------------------------------------------------------------------------
def build_lighting_and_cameras(col):
    # Lumière Soleil (ambiance Arzew ensoleillée)
    sun_data = bpy.data.lights.new(name="Soleil_Arzew", type='SUN')
    sun_data.energy = 4.0
    sun_data.angle = math.radians(1.5)
    sun_obj = bpy.data.objects.new("Soleil_Arzew", sun_data)
    sun_obj.rotation_euler = (math.radians(48), math.radians(18), math.radians(-35))
    link_obj(sun_obj, col)

    # Monde bleu ciel clair
    world = bpy.context.scene.world
    if world and world.use_nodes:
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.58, 0.74, 0.92, 1.0)
            bg.inputs[1].default_value = 0.85

    def add_cam(name, loc_dxf, target_dxf, lens=32.0):
        cam_data = bpy.data.cameras.new(name)
        cam_data.lens = lens
        cam_data.clip_start = 0.5
        cam_data.clip_end = 1500.0
        cam_obj = bpy.data.objects.new(name, cam_data)
        cam_obj.location = pt(*loc_dxf)
        direction = pt(*target_dxf) - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        return link_obj(cam_obj, col)

    cam1 = add_cam("Cam_01_Aerienne_Globale", (155.0, 22.0, 62.0), (96.0, 74.0, 25.0), lens=28.0)
    add_cam("Cam_02_Convoi_14m_Choc", (36.0, 50.0, 33.0), (81.5, 69.0, 28.0), lens=35.0)
    add_cam("Cam_03_Zoom_Rampe_U_Reseaux", (158.0, 74.0, 42.0), (118.0, 93.0, 24.0), lens=32.0)

    bpy.context.scene.camera = cam1


# ------------------------------------------------------------------------------
# EXÉCUTION PRINCIPALE
# ------------------------------------------------------------------------------
def main():
    if CLEAR_SCENE:
        clear_scene()

    # Création des 8 Collections structurées
    c_terrain = make_collection("01_Terrain_et_Voirie")
    c_s2      = make_collection("02_Poste_Controle_S2")
    c_bridge  = make_collection("03_Passerelle_Structure")
    c_piers   = make_collection("04_Piliers_et_Semelles_P1_P15")
    c_nets    = make_collection("05_Reseaux_Enterres_et_HT")
    c_cranes  = make_collection("06_Zones_Grutage_G1_G6")
    c_convoy  = make_collection("07_Convoi_et_Gabarit_14m")
    c_cam     = make_collection("08_Eclairage_et_Cameras")

    # Palette de matériaux PBR SONATRACH & HSE
    mats = {
        "terrain":       make_mat("Mat_Terrain_Arzew",     (0.68, 0.58, 0.44), roughness=0.92, alpha=0.82),
        "asphalt":       make_mat("Mat_Chaussee_2x2",      (0.16, 0.17, 0.19), roughness=0.85),
        "tpc":           make_mat("Mat_TPC_Beton",         (0.42, 0.48, 0.30), roughness=0.88),
        "ballast":       make_mat("Mat_Ballast_CHF",       (0.40, 0.36, 0.32), roughness=0.95),
        "concrete":      make_mat("Mat_Beton_Arme",        (0.65, 0.64, 0.61), roughness=0.80),
        "s2_wall":       make_mat("Mat_Poste_S2_Creme",    (0.86, 0.80, 0.68), roughness=0.75),
        "glass":         make_mat("Mat_Vitrage_S2",        (0.20, 0.30, 0.38), roughness=0.15, metallic=0.2),
        "white":         make_mat("Mat_Marquage_Blanc",    (0.95, 0.95, 0.95), roughness=0.60),
        "steel":         make_mat("Mat_Acier_Galva",       (0.45, 0.48, 0.52), roughness=0.38, metallic=0.82),
        "steel_dark":    make_mat("Mat_Acier_Anthracite",  (0.14, 0.16, 0.19), roughness=0.40, metallic=0.85),
        "deck":          make_mat("Mat_Tablier_Pieton",    (0.28, 0.30, 0.33), roughness=0.72),
        "org_sonatrach": make_mat("Mat_Orange_SONATRACH",  (0.93, 0.42, 0.05), roughness=0.35, metallic=0.15),
        "org_deep":      make_mat("Mat_Orange_Fonce",      (0.60, 0.20, 0.07), roughness=0.45),
        "hse_red":       make_mat("Mat_HSE_Rouge_Conflit", (0.78, 0.08, 0.08), roughness=0.40, emission=0.35),
        "hse_orange":    make_mat("Mat_HSE_Orange_Vigil",  (0.90, 0.45, 0.05), roughness=0.45, emission=0.20),
        "hse_green":     make_mat("Mat_HSE_Vert_Libre",    (0.10, 0.52, 0.18), roughness=0.45, emission=0.20),
        "pipe_42":       make_mat("Mat_Conduite_42_Brut",  (0.72, 0.04, 0.04), roughness=0.30, metallic=0.40),
        "pipe_gas":      make_mat("Mat_Conduite_Gaz_RGG3", (0.95, 0.50, 0.02), roughness=0.35, metallic=0.30),
        "pipe_water":    make_mat("Mat_Eau_UDE_RIZ",       (0.02, 0.42, 0.78), roughness=0.35, metallic=0.25),
        "purple":        make_mat("Mat_HTA_30kV",          (0.42, 0.10, 0.62), roughness=0.40, emission=0.25),
        "violet":        make_mat("Mat_Cables_BT",         (0.60, 0.22, 0.72), roughness=0.45),
        "cyan":          make_mat("Mat_Eau_DRE",           (0.00, 0.60, 0.68), roughness=0.40),
        "magenta_glow":  make_mat("Mat_HT_60_220kV_GRTE",  (0.85, 0.05, 0.42), roughness=0.25, emission=1.20),
        "elevator":      make_mat("Mat_Ascenseur_DXF",     (0.48, 0.12, 0.68), roughness=0.25, alpha=0.55),
        "crane_zone":    make_mat("Mat_Zone_Grue_G1_G6",   (0.85, 0.10, 0.10), roughness=0.50, alpha=0.38),
        "gauge_14m":     make_mat("Mat_Gabarit_14m_Choc",  (0.95, 0.12, 0.08), roughness=0.20, alpha=0.22),
        "vessel_metal":  make_mat("Mat_Chaudiere_Inox",    (0.76, 0.78, 0.80), roughness=0.22, metallic=0.92),
    }

    build_terrain_and_roads(c_terrain, mats)
    build_poste_s2(c_s2, mats)
    build_bridge_structure(c_bridge, mats)
    build_piers_and_footings(c_piers, mats)
    build_networks(c_nets, mats)
    build_crane_zones(c_cranes, mats)
    build_heavy_convoy_and_14m_gauge(c_convoy, mats)
    build_lighting_and_cameras(c_cam)

    # Ajuster l'affichage des vues 3D (clip_end = 1500 m pour éviter toute coupure)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.clip_end = 1500.0
                    space.shading.type = 'MATERIAL'

    print("=" * 72)
    print("SCÈNE 3D PASSERELLE POSTE S2 (SONATRACH ARZEW) GÉNÉRÉE AVEC SUCCÈS !")
    print("15 appuis (P1–P15) | 12 réseaux & HT 60/220 kV | 6 zones G1–G6 | Gabarit 14 m")
    print("=" * 72)


if __name__ == "__main__":
    main()
