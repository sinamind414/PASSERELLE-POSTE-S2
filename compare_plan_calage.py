# -*- coding: utf-8 -*-
"""Comparaison 1:1 — plan ENCC 01/12 vs levé SONATRACH RIZ calé 26/11."""
import json, os, math, collections
import numpy as np

B = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
plan = json.load(open(os.path.join(B, "plan_imp.json"), encoding="utf-8"))
riz  = json.load(open(os.path.join(B, "riz_26112026.json"), encoding="utf-8"))
prof = json.load(open(os.path.join(B, "profil_long2.json"), encoding="utf-8"))

# --- calage RIZ ---
O = np.array([732659.0, 782644.2]); TH = math.radians(-26.30)
UA = np.array([math.cos(TH), math.sin(TH)]); UC = np.array([-math.sin(TH), math.cos(TH)])
def loc(p):
    d = np.array(p[:2]) - O
    return (round(float(d @ UA),2), round(float(d @ UC),2))

def layer_pts(data, layer):
    out=[]
    for e in data["entities"]:
        if e["layer"].upper() == layer.upper():
            for p in e["pts"]:
                if abs(p[0]) > 100000: out.append(p)
    return out

print("=== 1. VERIFICATION DU CALAGE (memes reseaux dans les 2 DXF) ===")
pairs = [
    ("HY-_42P-BRUT_SPM", "HY- 42P-BRUT_SPM"),
    ("EAU-FERGOUG_-900", "EAU-FERGOUG -900"),
    ("CONDUITE_GAZ_PROJETEE_RGG3", "CONDUITE GAZ PROJETEE RGG3"),
    ("E_30KV_HORS_SERVICE", "E_30KV HORS SERVICE"),
    ("EAU-CHELEF-D800", "EAU chelef D800"),
]
for lp, lr in pairs:
    a = layer_pts(plan, lp); b = layer_pts(riz, lr)
    if not a or not b:
        print("  %-28s plan=%d riz=%d" % (lp, len(a), len(b))); continue
    pa = np.array([loc(p) for p in a]); pb = np.array([loc(p) for p in b])
    # distance moyenne entre nuages (appariement par plus proche voisin approx)
    dmin = min(np.linalg.norm(pa[i]-pb[j]) for i in range(min(50,len(pa))) for j in range(min(50,len(pb))))
    print("  %-28s plan=%4d pts riz=%4d pts | ecart min=%.3f m | centre plan=%s riz=%s" % (
        lp[:28], len(a), len(b), dmin,
        tuple(np.round(pa.mean(axis=0),1)), tuple(np.round(pb.mean(axis=0),1))))

print("\n=== 2. COUCHES RESEAUX DANS LE PLAN ENCC ===")
layp = collections.Counter(e["layer"] for e in plan["entities"])
nets = [k for k in layp if any(s in k.upper() for s in ["HY-","RGG3","30KV","EAU","FIBRE","F.O","GAZ","HT","BUSE","INCENDIE","CABLE","TELECOM"])]
print("  %d calques reseaux" % len(nets))
for k in sorted(nets): print("   ", k, layp[k])

print("\n=== 3. PROFIL EN LONG — altitude ligne projet ===")
zprojet = []
for e in prof["entities"]:
    for p in e["pts"]:
        if 26.0 <= p[2] <= 30.0 and len(prof["entities"]) > 0:
            zprojet.append((p[0], p[1], p[2]))
print("  points Z 26-30:", len(zprojet))
if zprojet:
    zs=[p[2] for p in zprojet]
    print("  Z min/max:", round(min(zs),2), round(max(zs),2))
