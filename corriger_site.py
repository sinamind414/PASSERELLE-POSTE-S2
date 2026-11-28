# -*- coding: utf-8 -*-
"""Correction du site d'après la photo Google Earth : stade au nord, voirie large, parkings."""
import bpy, json, os, math
from mathutils import Vector

BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
BLEND = os.path.join(BASE, "maquette_projet_reel.blend")
topo = json.load(open(os.path.join(BASE, "topo_polylines.json"), encoding="utf-8"))

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
col = bpy.data.collections.get("PROJET_REEL_S2") or scene.collection

def mat(n, rgba, metal=0, rough=.8):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgba
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m

M_STADE = mat("Stade pelouse", (.16,.40,.18,1))
M_LIGNE = mat("Lignes terrain", (.92,.92,.88,1))
M_ROUTE = mat("Voirie large", (.16,.16,.17,1))
M_PARK = mat("Parking", (.20,.20,.21,1))
M_BLANC = mat("Marquage parking", (.90,.90,.86,1))
M_GRIL = mat("Cloture", (.55,.55,.58,1),.6,.5)

def box(n, c, s, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    o=bpy.context.object; o.name=n; o.scale=s; o.data.materials.append(m)
    for k in list(o.users_collection): k.objects.unlink(o)
    col.objects.link(o); return o

def beam(n,a,b,w,h,m):
    a=Vector(a); b=Vector(b); d=b-a; L=d.length
    if L<1e-4: return
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.object; o.name=n; o.scale=(L,w,h)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('X','Z')
    o.location=(a+b)/2; o.data.materials.append(m)
    for k in list(o.users_collection): k.objects.unlink(o)
    col.objects.link(o); return o

def ribbon(name, pts, width, m):
    """Surface routière suivant une polyligne (largeur constante en plan)."""
    if len(pts)<2: return
    v=[]; f=[]
    for i,p in enumerate(pts):
        prev=Vector(pts[max(0,i-1)]); nxt=Vector(pts[min(len(pts)-1,i+1)])
        d=nxt-prev; d.z=0
        if d.length<1e-6: continue
        n=Vector((-d.y,d.x)).normalized()*width/2
        v.append((p[0]+n.x,p[1]+n.y,p[2])); v.append((p[0]-n.x,p[1]-n.y,p[2]))
    for i in range(len(v)//2-1):
        a=2*i; f.append((a,a+1,a+3,a+2))
    if not v: return
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update()
    o=bpy.data.objects.new(name,me); col.objects.link(o); o.data.materials.append(m)

# ---------------------------------------------------------------- 1. RETRAIT ANCIEN STADE
for o in list(scene.objects):
    if o.name.startswith("Stade_") or o.name == "LBL_STADE":
        bpy.data.objects.remove(o, do_unlink=True)
print("Ancien stade retire")

# --------------------------------------------- 2. STATDE REPOSITIONNE (NORD DU POSTE)
# Photo : poste S2 ~ (82,27) DXF ; stade ~145 m au nord, même axe X
SX, SY, SZ = 82.0, 172.0, 22.5
box("Stade_pelouse",(SX,SY,SZ),(100,60,.35),M_STADE)
for yy in (SY-30, SY+30): box("Stade_ligne_bord",(SX,yy,SZ+.22),(100,.35,.05),M_LIGNE)
box("Stade_ligne_milieu",(SX,SY,SZ+.22),(.35,60,.05),M_LIGNE)
for xx in (SX-50, SX+50): box("Stade_ligne_but",(xx,SY,SZ+.22),(.35,16,.05),M_LIGNE)
for xx in (SX-50, SX+50): box("Stade_ligne_surface",(xx,SY,SZ+.22),(5.5,40,.05),M_LIGNE)
bpy.ops.object.text_add(location=(SX,SY,SZ+1.5))
t=bpy.context.object; t.name="LBL_STADE"; t.data.body="STADE SONATRACH"; t.data.size=4.0
t.data.align_x='CENTER'; t.data.materials.append(M_LIGNE)
for k in list(t.users_collection): k.objects.unlink(t)
col.objects.link(t)
print("Stade repositionne a (%.1f, %.1f)"%(SX,SY))

# ---------------------------------------------- 3. VOIRIE LARGE (depuis les axes topo)
for i,pl in enumerate(topo["TPX_ROUTES_AXES"]):
    ribbon("Voirie_large_%02d"%i, pl["pts"], 13.0, M_ROUTE)
for i,pl in enumerate(topo["TPX_ROUTES_CONTOURS"]):
    if len(pl["pts"])>=10:
        ribbon("Accotement_%02d"%i, pl["pts"], 2.0, M_PARK)
print("Voirie large ajoutee")

# ----------------------------------- 4. PARKINGS A LIGNES (pres du poste S2)
for i in range(6):
    x=48+i*7.5; y=12
    box("Parking_bande_%02d"%i,(x,y,26.0),(6.5,12,.2),M_PARK)
    for k in range(4):
        box("Parking_ligne_%02d_%d"%(i,k),(x-2.9+k*1.9,y,26.12),(.16,11,.04),M_BLANC)
print("Parkings ajoutes")

# ------------------------------- 5. CLOTURES / ENCLOS INDUSTRIEL AU NORD DE L'AUTOROUTE
for i,y in enumerate([112,124,136,148]):
    beam("Cloture_%02d"%i,(20,y,29),(190,y,29),.08,.08,M_GRIL)
print("Clotures ajoutees")

# ----------------------------------------------------------- 6. CAMERA + SAUVEGARDE
cam = scene.objects.get("Cam_Projet")
if cam:
    scene.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("TERMINE -", BLEND)