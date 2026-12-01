# -*- coding: utf-8 -*-
"""Vérifie d'où viennent les distances cotées du plan ENCC."""
import json, os, re, collections
B = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
plan = json.load(open(os.path.join(B, "plan_imp.json"), encoding="utf-8"))
prof = json.load(open(os.path.join(B, "profil_long2.json"), encoding="utf-8"))

print("=== CALQUES D'ANNOTATION / COTATION DANS LE PLAN ===")
lay = collections.Counter(e["layer"] for e in plan["entities"])
for k,v in sorted(lay.items()):
    ku=k.upper()
    if any(s in ku for s in ["DIM","ANNO","COTE","TEXTE","NOTE","CARTOUCHE","TABLEAU"]):
        print("  %-40s %d" % (k,v))

print("\n=== TEXTES DETECTES (A-ANNO-DIMS) ===")
texts=[]
for e in plan["entities"]:
    if "ANNO-DIMS" in e["layer"].upper():
        # texte dans pairs? le parseur ascii ne garde que pts; cherchons via re dans fichier
        pass
print("(voir recherche brute ci-dessous)")

# lecture brute des textes de cotation
f = r"C:\Users\zakaria\Downloads\plan d'implantation des fonations avec passerrelle.dxf"
lines = open(f, encoding="cp1252", errors="replace").read().splitlines()
vals=[]
i=0
while i < len(lines)-1:
    if lines[i].strip()=="1":
        v=lines[i+1].strip()
        if v and re.match(r'^[<>]?\s*\d+[.,]?\d*$', v): vals.append(v)
    i+=2
print("  nombres extraits (codes 1):", len(vals))
print("  echantillon:", vals[:60])

print("\n=== PROFIL : textes de cotes ===")
f2 = r"C:\Users\zakaria\Downloads\profil en long passerelle.dxf"
l2 = open(f2, encoding="cp1252", errors="replace").read().splitlines()
v2=[]; i=0
while i < len(l2)-1:
    if l2[i].strip()=="1":
        v=l2[i+1].strip()
        if v and re.match(r'^[<>]?\s*\d+[.,]?\d*$', v): v2.append(v)
    i+=2
print("  nombres:", len(v2), "echantillon:", v2[:60])
