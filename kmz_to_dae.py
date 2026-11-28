# -*- coding: utf-8 -*-
"""Convertit le GLB du KMZ en COLLADA .dae via Blender, puis réécrit le KMZ."""
import os, zipfile, subprocess, shutil
BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
KMZ = os.path.join(BASE, "passerelle_P1_P15_wgs84.kmz")
TMP = os.path.join(BASE, "_export_kmz_tmp")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe"

os.makedirs(TMP, exist_ok=True)
# 1. extraction du GLB
with zipfile.ZipFile(KMZ) as z:
    glb_in = os.path.join(TMP, "modele.glb")
    with open(glb_in, "wb") as f:
        f.write(z.read("passerelle_3d.glb"))
    kml = z.read("doc.kml").decode("utf-8")
    obj = z.read("passerelle_3d.obj")

# 2. conversion GLB -> DAE via Blender
dae_out = os.path.join(TMP, "passerelle_3d.dae")
conv_py = os.path.join(TMP, "glb2dae.py")
with open(conv_py, "w", encoding="utf-8") as f:
    f.write("import bpy, sys\n")
    f.write("bpy.ops.wm.read_factory_settings(use_empty=True)\n")
    f.write("bpy.ops.import_scene.gltf(filepath=r'%s')\n" % glb_in)
    f.write("bpy.ops.wm.collada_export(filepath=r'%s')\n" % dae_out)
    f.write("print('DAE_OK')\n")
r = subprocess.run([BLENDER, "--background", "--python", conv_py],
                   capture_output=True, text=True, timeout=180)
print("Blender exit:", r.returncode)
print([l for l in r.stdout.splitlines() if "DAE_OK" in l or "Error" in l][:5])
if not os.path.exists(dae_out):
    print("ECHEC conversion DAE:", r.stderr[-600:])
    raise SystemExit(1)

# 3. KML avec href DAE
kml = kml.replace("passerelle_3d.glb", "passerelle_3d.dae")
kml_path = os.path.join(TMP, "doc_dae.kml")
with open(kml_path, "w", encoding="utf-8") as f:
    f.write(kml)

# 4. KMZ final
with zipfile.ZipFile(KMZ, "w", compression=zipfile.ZIP_DEFLATED) as z:
    z.write(kml_path, arcname="doc.kml")
    z.write(dae_out, arcname="passerelle_3d.dae")
    z.writestr("passerelle_3d.obj", obj)
print("KMZ rewrote avec DAE:", KMZ, os.path.getsize(KMZ)//1024, "Ko")
