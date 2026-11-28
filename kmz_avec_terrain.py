# -*- coding: utf-8 -*-
"""Remplace le modèle du KMZ par passerelle + topographie simplifiée (OBJ), en DAE."""
import os, zipfile, trimesh
import numpy as np

BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
TMP = os.path.join(BASE, "_export_kmz_tmp")
KMZ = os.path.join(BASE, "passerelle_P1_P15_wgs84.kmz")
OBJ = r"C:\Users\zakaria\Desktop\Fichier3D.obj"
Z_P1 = 28.4  # altitude d'ancrage du KMZ (sol 18,4 + garde 10)

# 1. chargement des deux maillages
terrain = trimesh.load(OBJ, force="mesh")
pont = trimesh.load(os.path.join(TMP, "modele_real.glb"))
pont = pont.dump(concatenate=True)
print("Terrain OBJ:", len(terrain.vertices), "sommets,", len(terrain.faces), "faces")
print("Passerelle GLB:", len(pont.vertices), "sommets,", len(pont.faces), "faces")

# 2. alignement : OBJ centré sur l'origine -> même repère local que la passerelle (P1=0)
tert = terrain.copy()
tert.apply_translation([0.0, 0.0, -Z_P1])
print("Terrain translate Z de %.1f -> Z local %.1f..%.1f" % (
    -Z_P1, tert.vertices[:, 2].min(), tert.vertices[:, 2].max()))

# 3. fusion
verts = np.vstack([np.asarray(tert.vertices), np.asarray(pont.vertices)])
f1 = np.asarray(tert.faces, dtype=int)
f2 = np.asarray(pont.faces, dtype=int) + len(tert.vertices)
faces = np.vstack([f1, f2]).astype(int)
print("Fusion:", len(verts), "sommets,", len(faces), "faces")

# 4. DAE minimal
pos = " ".join("%.6f %.6f %.6f" % tuple(v) for v in verts)
fs = " ".join("%d %d %d" % tuple(f) for f in faces)
dae = f'''<?xml version="1.0" encoding="utf-8"?>
<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">
  <asset><contributor><authoring_tool>BIM S2</authoring_tool></contributor>
  <created>2026-11-28T00:00:00</created><modified>2026-11-28T00:00:00</modified>
  <unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>
  <library_geometries>
    <geometry id="scene_s2" name="Passerelle_et_Terrain_S2">
      <mesh>
        <source id="p">
          <float_array id="pa" count="{len(verts)*3}">{pos}</float_array>
          <technique_common><accessor source="#pa" count="{len(verts)}" stride="3">
            <param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/>
          </accessor></technique_common>
        </source>
        <vertices id="v"><input semantic="POSITION" source="#p"/></vertices>
        <triangles count="{len(faces)}"><input semantic="VERTEX" source="#v" offset="0"/><p>{fs}</p></triangles>
      </mesh>
    </geometry>
  </library_geometries>
  <library_visual_scenes><visual_scene id="Scene" name="Scene">
    <node id="n" name="S2" type="NODE"><instance_geometry url="#scene_s2"/></node>
  </visual_scene></library_visual_scenes>
  <scene><instance_visual_scene url="#Scene"/></scene>
</COLLADA>
'''
dae_path = os.path.join(TMP, "scene_complete.dae")
with open(dae_path, "w", encoding="utf-8") as f:
    f.write(dae)
print("DAE:", os.path.getsize(dae_path)//1024, "Ko")

# 5. KMZ final
with zipfile.ZipFile(KMZ) as z:
    kml = z.read("doc.kml").decode("utf-8")
kml = kml.replace("Passerelle 3D (P1-P15) + Convoi 14 m", "Passerelle S2 + Topographie simplifiee")
with zipfile.ZipFile(KMZ, "w", compression=zipfile.ZIP_DEFLATED) as z:
    z.writestr("doc.kml", kml)
    z.write(dae_path, arcname="passerelle_3d.dae")
print("KMZ mis a jour:", KMZ, os.path.getsize(KMZ)//1024, "Ko")
