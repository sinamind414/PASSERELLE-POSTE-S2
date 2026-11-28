# -*- coding: utf-8 -*-
"""Convertit le GLB réel en COLLADA .dae minimal et réécrit le KMZ pour Google Earth Pro."""
import os, zipfile, trimesh
import numpy as np

BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
TMP = os.path.join(BASE, "_export_kmz_tmp")
KMZ = os.path.join(BASE, "passerelle_P1_P15_wgs84.kmz")
GLB_REAL = os.path.join(TMP, "modele_real.glb")
DAE = os.path.join(TMP, "passerelle_3d.dae")

scene = trimesh.load(GLB_REAL)
mesh = scene.dump(concatenate=True)
V = np.asarray(mesh.vertices, dtype=float)
F = np.asarray(mesh.faces, dtype=int)
print("Sommets:", len(V), "Faces:", len(F))

pos = " ".join("%.6f %.6f %.6f" % (x, y, z) for x, y, z in V)
faces = " ".join("%d %d %d" % (int(a), int(b), int(c)) for a, b, c in F)
dae = f'''<?xml version="1.0" encoding="utf-8"?>
<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">
  <asset>
    <contributor><authoring_tool>BIM S2 - COLLADA minimal</authoring_tool></contributor>
    <created>2026-11-28T00:00:00</created>
    <modified>2026-11-28T00:00:00</modified>
    <unit name="meter" meter="1"/>
    <up_axis>Z_UP</up_axis>
  </asset>
  <library_geometries>
    <geometry id="passerelle" name="Passerelle_P1_P15_Convoi14">
      <mesh>
        <source id="passerelle-positions">
          <float_array id="passerelle-positions-array" count="{len(V)*3}">{pos}</float_array>
          <technique_common>
            <accessor source="#passerelle-positions-array" count="{len(V)}" stride="3">
              <param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/>
            </accessor>
          </technique_common>
        </source>
        <vertices id="passerelle-vertices">
          <input semantic="POSITION" source="#passerelle-positions"/>
        </vertices>
        <triangles count="{len(F)}">
          <input semantic="VERTEX" source="#passerelle-vertices" offset="0"/>
          <p>{faces}</p>
        </triangles>
      </mesh>
    </geometry>
  </library_geometries>
  <library_visual_scenes>
    <visual_scene id="Scene" name="Scene">
      <node id="passerelle-node" name="Passerelle" type="NODE">
        <matrix>1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1</matrix>
        <instance_geometry url="#passerelle"/>
      </node>
    </visual_scene>
  </library_visual_scenes>
  <scene><instance_visual_scene url="#Scene"/></scene>
</COLLADA>
'''
with open(DAE, "w", encoding="utf-8") as f:
    f.write(dae)
print("DAE ecrit:", os.path.getsize(DAE)//1024, "Ko")

with zipfile.ZipFile(KMZ) as z:
    kml = z.read("doc.kml").decode("utf-8")
    obj = z.read("passerelle_3d.obj")
kml = kml.replace("passerelle_3d.glb", "passerelle_3d.dae")
kml_path = os.path.join(TMP, "doc_final.kml")
with open(kml_path, "w", encoding="utf-8") as f:
    f.write(kml)
with zipfile.ZipFile(KMZ, "w", compression=zipfile.ZIP_DEFLATED) as z:
    z.write(kml_path, arcname="doc.kml")
    z.write(DAE, arcname="passerelle_3d.dae")
    z.write(GLB_REAL, arcname="passerelle_3d.glb")
    z.writestr("passerelle_3d.obj", obj)
print("KMZ final:", KMZ, os.path.getsize(KMZ)//1024, "Ko")
