# -*- coding: utf-8 -*-
"""
MAQUETTE REELLE — Projet Passerelle Piétonne S2 (Arzew)
Reconstruction depuis :
 - topoexport_3D_modeling.dxf (vrai levé topo : niveaux, routes, voie ferrée, arbres)
 - passerelle -Plan Masse2.dxf (appuis réels 75A→750, garde-corps, réseaux)
 - plans 3D SEGMAR/BOUAYADA (canopée orange, treillis, piles en V, stade, abris)
"""
import bpy, json, os, math, sys
from mathutils import Vector

SKIP_RENDER = "--no-render" in sys.argv

BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
RENDERS = os.path.join(BASE, "renders_reel")
os.makedirs(RENDERS, exist_ok=True)
topo = json.load(open(os.path.join(BASE, "topo_polylines.json"), encoding="utf-8"))
topo_ent = json.load(open(os.path.join(BASE, "topo_entities.json"), encoding="utf-8"))
reel = json.load(open(os.path.join(BASE, "passerelle_reelle.json"), encoding="utf-8"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
col = bpy.data.collections.new("PROJET_REEL_S2")
scene.collection.children.link(col)

def mat(n, rgba, metal=0, rough=.7):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgba
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m

M = {
 "sol": mat("Sol",(.60,.57,.48,1)),
 "n20": mat("Niv 20",(.22,.45,.85,1)), "n25": mat("Niv 25",(.15,.65,.45,1)),
 "n30": mat("Niv 30",(.88,.78,.18,1)), "n35": mat("Niv 35",(.92,.45,.10,1)),
 "n40": mat("Niv 40",(.80,.12,.12,1)),
 "route": mat("Voirie",(.17,.17,.18,1)), "rail": mat("Rail",(.40,.38,.35,1)),
 "acier": mat("Treillis acier",(.50,.54,.60,1),.85,.35),
 "beton": mat("Béton piles",(.72,.72,.70,1),0,.85),
 "orange": mat("Canopée orange",(.95,.48,.08,1),.15,.5),
 "garde": mat("Garde-corps",(.35,.38,.42,1),.7,.4),
 " verd": mat("Pelouse stade",(.18,.45,.20,1)),
 "ligne": mat("Lignes stade",(.92,.92,.90,1)),
 "abr": mat("Abris bus",(.80,.82,.84,1),.3,.5),
 "mur": mat("Murs soutènement",(.78,.68,.55,1),0,.9),
 "txt": mat("Annotations",(.02,.02,.02,1)),
}

def box(n, c, s, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    o=bpy.context.object; o.name=n; o.scale=s; o.data.materials.append(m)
    for k in list(o.users_collection): k.objects.unlink(o)
    col.objects.link(o); return o

def beam(n, a, b, w, h, m):
    a=Vector(a); b=Vector(b); d=b-a; L=d.length
    if L<1e-5: return None
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.object; o.name=n; o.scale=(L,w,h)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('X','Z')
    o.location=(a+b)/2; o.data.materials.append(m)
    for k in list(o.users_collection): k.objects.unlink(o)
    col.objects.link(o); return o

def tube(n, pts, r, m):
    if len(pts)<2: return None
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='3D'
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(p[0],p[1],p[2],1)
    cu.bevel_depth=r; cu.bevel_resolution=2; cu.resolution_u=1
    o=bpy.data.objects.new(n,cu); col.objects.link(o); o.data.materials.append(m); return o

def label(t, loc, size=2.2, m=None):
    bpy.ops.object.text_add(location=loc)
    o=bpy.context.object; o.name="LBL_"+str(t)[:16]; o.data.body=str(t)
    o.data.size=size; o.data.align_x='CENTER'; o.data.align_y='CENTER'
    o.data.materials.append(m or M["txt"])
    for k in list(o.users_collection): k.objects.unlink(o)
    col.objects.link(o); return o

def level_mat(z):
    return min(((20,M["n20"]),(25,M["n25"]),(30,M["n30"]),(35,M["n35"]),(40,M["n40"])),
               key=lambda k:abs(k[0]-z))[1]

# ---------------------------------------------------------------- 1. TOPO
zmin=min(p[2] for pl in topo["TPX_RELIEF_COURBES_NIVEAU"] for p in pl["pts"])
box("Sol_base",(110,62,zmin-0.6),(520,360,1.2),M["sol"])
for i,pl in enumerate(topo["TPX_RELIEF_COURBES_NIVEAU"]):
    z=sum(p[2] for p in pl["pts"])/len(pl["pts"])
    tube("Courbe_niveau_%02d"%i,pl["pts"],0.18,level_mat(z))
for e in topo_ent["entities"]:
    if e["layer"]=="TPX_RELIEF_COURBES_NIVEAU_TEXTE" and e["text"] and e["pts"]:
        x,y,z=e["pts"][0]; label(e["text"],(x,y,z+0.6),2.6)
for k,r in (("TPX_ROUTES_CONTOURS",.24),("TPX_ROUTES_AXES",.13)):
    for i,pl in enumerate(topo[k]): tube("%s_%02d"%(k,i),pl["pts"],r,M["route"])
for i,pl in enumerate(topo["TPX_VOIES_FERREES_AXES"]):
    tube("Voie_ferree_%02d"%i,pl["pts"],.22,M["rail"])
print("Topo -> courbes/routes/voie ferrée OK")

# ------------------------------------------- 2. VEGETATION (62 arbres DXF)
ntree=0
for e in topo_ent["entities"]:
    if e["layer"]=="TPX_VEGETATION_ARBRES_INDIVIDUELS" and e["pts"]:
        x,y,z=e["pts"][0]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=5,radius=1.6,location=(x,y,z+2.2))
        o=bpy.context.object; o.name="Arbre_%02d"%ntree
        o.data.materials.append(M["n25"])
        for k in list(o.users_collection): k.objects.unlink(o)
        col.objects.link(o); ntree+=1
print("Arbres du levé:",ntree)

# ------------------------------------------------ 3. BATIMENT POSTE S2
box("Poste_controle_S2",(68,24,31),(30,16,6),M["beton"])
box("Poste_controle_S2_toit",(68,24,34.2),(31,17,.4),M["acier"])
label("poste contrôle S2",(68,24,35.6),3.0)

# -------------------------------------------- 4. STADE (vu sur plan 3d 1)
# Position estimée d'après l'axonométrie SEGMAR (à droite de la voie ferrée)
CX,CY=232,132
box("Stade_pelouse",(CX,CY,25.4),(96,58,.3),M[" verd"])
for yy in (CY-29,CY+29):
    box("Stade_touche",(CX,yy,25.6),(96,.25,.05),M["ligne"])
box("Stade_milieu",(CX,CY,25.6),(.25,58,.05),M["ligne"])
box("Stade_cercle",(CX,CY,25.6),(.3,.3,.05),M["ligne"])
for xx in (CX-48,CX+48):
    box("Stade_but",(xx,CY,25.6),(.3,16,.05),M["ligne"])
label("STADE",(CX,CY,27.5),4.0)

# ------------------------------------- 5. ABRIS BUS (plan 3d 1 / rendu)
for i,(x,y) in enumerate([(104,58),(116,57),(128,56),(140,55),(152,54)]):
    box("Abri_bus_%02d"%i,(x,y,25.6),(8,4,.25),M["abr"])
    for dx in (-3.6,3.6):
        box("Abri_poteau_%02d_%s"%(i,dx),(x+dx,y,24.3),(.2,.2,2.6),M["acier"])

# ---------------------------------- 6. MURS DE SOUTENEMENT (orange plans)
for i,y in enumerate([22,34,46,58,70]):
    beam("Mur_sout_%02d"%i,(76,y,22),(76,y+11,22),.6,4.2,M["mur"])

# ----------------------------------------------- 7. PASSERELLE REELLE
MAIN=[("P1",81.83,27.14,27.3),("P2",81.83,36.24,25.1),("P3",81.50,48.30,23.0),
      ("P4",81.50,60.77,22.4),("P5",81.50,74.73,22.65),("P6",81.50,84.94,22.75)]
RAMP=[("P7",86.63,89.90),("P8",100.61,89.52),("P9",112.61,89.22),
      ("P10",124.60,88.93),("P11",136.59,88.50),("P12",143.39,93.10),
      ("P13",138.70,98.60),("P14",129.02,99.28),("P15",117.32,100.28)]
ZD=33.6; W=3.0; T=.32
rz={n: ZD+(28.1-ZD)*(i/(len(RAMP)-1)) for i,(n,x,y) in enumerate(RAMP)}
chain=[(MAIN[-1][1],MAIN[-1][2],ZD,"P6")]+[(x,y,rz[n],n) for n,x,y in RAMP]

def truss(n,a,b,za,zb):
    """Deux longerons + montants + diagonales (treillis)."""
    a=Vector((a[0],a[1])); b=Vector((b[0],b[1])); d=b-a; L=d.length
    if L<.1: return
    nv=d.normalized(); perp=Vector((-nv.y,nv.x))*(W/2-.08)
    for s,side in ((1,"L"),(-1,"R")):
        off=perp*s
        A=(a.x+off.x,a.y+off.y,za-.55); B=(b.x+off.x,b.y+off.y,zb-.55)
        At=(a.x+off.x,a.y+off.y,za+.15); Bt=(b.x+off.x,b.y+off.y,zb+.15)
        beam("Chord_bas_%s_%s"%(n,side),A,B,.09,.09,M["acier"])
        beam("Chord_haut_%s_%s"%(n,side),At,Bt,.07,.07,M["acier"])
        k=max(1,int(L//1.8))
        for j in range(k):
            t1=j/k; t2=(j+1)/k
            p1=(a.x+off.x+d.x*t1, a.y+off.y+d.y*t1, za+(zb-za)*t1-.55)
            p2=(a.x+off.x+d.x*t2, a.y+off.y+d.y*t2, za+(zb-za)*t2+.15)
            beam("Diag_%s_%s_%d"%(n,side,j),p1,p2,.05,.05,M["acier"])
            if j%2==0:
                beam("Mont_%s_%s_%d"%(n,side,j),p1,(p1[0],p1[1],p1[2]+.7),.05,.05,M["acier"])

def v_pier(n,x,y,zd):
    """Pile en V : deux jambes inclinées."""
    z0=min(22.5,zd-6)
    for s in (-1,1):
        beam("PileV_%s_%s"%(n,s),(x+s*2.2,y+s*1.4,z0),(x+s*.5,y+s*.3,zd-.6),.55,.55,M["beton"])
    beam("PileV_trav_%s"%n,(x-2.2,y-1.4,z0+.4),(x+2.2,y+1.4,z0+.4),.3,.3,M["beton"])

# tablier + treillis principal
for i in range(len(MAIN)-1):
    n0,x0,y0,z0=MAIN[i]; n1,x1,y1,z1=MAIN[i+1]
    beam("Tablier_%s_%s"%(n0,n1),(x0,y0,ZD),(x1,y1,ZD),W,T,M["acier"])
    truss("%s_%s"%(n0,n1),(x0,y0),(x1,y1),ZD,ZD)
# tablier + treillis rampe
for i in range(len(chain)-1):
    x0,y0,z0,n0=chain[i]; x1,y1,z1,n1=chain[i+1]
    beam("Tablier_%s_%s"%(n0,n1),(x0,y0,z0),(x1,y1,z1),W,T,M["acier"])
    truss("%s_%s"%(n0,n1),(x0,y0),(x1,y1),z0,z1)
# piles en V sur tous les appuis
for n,x,y,z in MAIN: v_pier(n,x,y,ZD)
for n,x,y in RAMP: v_pier(n,x,y,rz[n])
# garde-corps réels (nuage DXF filtré sur le corridor passerelle)
gr=[g for g in reel["railings"] if 78<=g["x"]<=150 and 24<=g["y"]<=104]
for i,g in enumerate(gr):
    box("Garde_corps_%04d"%i,(g["x"],g["y"],ZD+.95),(.12,.12,1.0),M["garde"])
print("Garde-corps DXF posés:",len(gr))

# canopée ondulée orange sur la travée principale
nx,ny=46,10
verts=[]; faces=[]
for i in range(nx+1):
    t=i/nx
    x=81.7; y=27.14+(84.94-27.14)*t
    for j in range(ny+1):
        u=j/ny
        xx=x+(u-.5)*6.4
        zz=ZD+2.6+0.9*math.sin(t*math.pi*3)+0.25*math.sin(u*math.pi)
        verts.append((xx,y,zz))
for i in range(nx):
    for j in range(ny):
        a=i*(ny+1)+j; b=(i+1)*(ny+1)+j
        faces.append((a,b,b+1,a+1))
me=bpy.data.meshes.new("Canopee"); me.from_pydata(verts,[],faces); me.update()
ob=bpy.data.objects.new("Canopee_orange",me); col.objects.link(ob); ob.data.materials.append(M["orange"])
for i in range(0,nx,4):
    t=i/nx; y=27.14+(84.94-27.14)*t
    beam("Nervure_canopee_%02d"%i,(78.5,y,ZD+2.6),(84.9,y,ZD+2.6),.06,.06,M["acier"])
print("Canopée + treillis + piles V OK")

# annotations axes
for n,x,y,z in MAIN:
    beam("Repere_"+n,(x,y,z),(x,y,ZD+3.0),.06,.06,M["txt"]); label(n,(x,y-2,ZD+3.6),2.4)
for n,x,y in RAMP:
    beam("Repere_"+n,(x,y,28),(x,y,rz[n]+3),.06,.06,M["txt"]); label(n,(x,y+2,rz[n]+3.5),2.2)
label("PASSERELLE S2 — PROJET REEL",(110,15,38),4.0)

# ------------------------------------------------------------- 8. CYCLES
w=bpy.data.worlds.new("Ciel"); scene.world=w; w.use_nodes=True
bg=w.node_tree.nodes["Background"]; bg.inputs[0].default_value=(.55,.68,.85,1); bg.inputs[1].default_value=1.0
bpy.ops.object.light_add(type='SUN',location=(60,-40,140)); s=bpy.context.object
s.data.energy=3.2; s.rotation_euler=(math.radians(50),0,math.radians(35))
bpy.ops.object.light_add(type='AREA',location=(200,160,100)); f=bpy.context.object
f.data.energy=140000; f.data.size=110; f.rotation_euler=(math.radians(55),0,math.radians(210))

def cam(n,loc,look,lens=45,ortho=False,scale=500):
    cd=bpy.data.cameras.new(n); o=bpy.data.objects.new(n,cd); scene.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if ortho: cd.type='ORTHO'; cd.ortho_scale=scale
    else: cd.lens=lens
    return o
c1=cam("Cam_Projet",(330,-150,230),(115,65,22),40)
c2=cam("Cam_Plan",(115,65,300),(115,65,0),ortho=True,scale=460)
c3=cam("Cam_Passerelle",(190,40,90),(115,68,30),46)
scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=24
scene.cycles.use_denoising=True; scene.render.resolution_x=1600; scene.render.resolution_y=900
scene.view_settings.view_transform='Standard'
for c,fn in ((c1,"projet_reel_vue.png"),(c2,"projet_reel_plan.png"),(c3,"projet_reel_pass.png")):
    if SKIP_RENDER: continue
    scene.camera=c; scene.render.filepath=os.path.join(RENDERS,fn); bpy.ops.render.render(write_still=True)
scene.camera=c1
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,"maquette_projet_reel.blend"))
print("TERMINE")