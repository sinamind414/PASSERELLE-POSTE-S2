# -*- coding: utf-8 -*-
"""Analyse des cotations A-ANNO-DIMS : que mesurent-elles ?"""
import re, json, os, collections
B = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
f = r"C:\Users\zakaria\Downloads\plan d'implantation des fonations avec passerrelle.dxf"
lines = open(f, encoding="cp1252", errors="replace").read().splitlines()

# extraire les entites TEXT avec leur calque, valeur, insertion
ents=[]; i=0
while i < len(lines)-1:
    if lines[i].strip()=="0" and lines[i+1].strip()=="TEXT":
        e={"layer":"","text":"","x":None,"y":None}
        j=i+2
        while j < len(lines)-1 and lines[j].strip()!="0":
            c=lines[j].strip(); v=lines[j+1].strip()
            if c=="8": e["layer"]=v
            elif c=="1": e["text"]=v
            elif c=="10": e["x"]=v
            elif c=="20": e["y"]=v
            j+=2
        ents.append(e); i=j
    else: i+=2
print("TEXT entities:", len(ents))
byl=collections.Counter(e["layer"] for e in ents)
print("par calque:", byl.most_common(10))

print("\n=== TEXTES A-ANNO-DIMS (echantillon 40) ===")
a=[e for e in ents if "ANNO-DIMS" in e["layer"].upper()]
for e in a[:40]:
    print("  '%s' @ (%s,%s)" % (e["text"], e["x"], e["y"]))

print("\n=== TEXTES CARTOUCHE ===")
c=[e for e in ents if "CARTOUCHE" in e["layer"].upper()]
for e in c[:30]:
    print("  '%s'" % e["text"])

# Les valeurs 5.33 / 6.91 / 0.00 apparaissent-elles ?
allt=[e["text"] for e in ents]
for val in ["0.00","0,00","5.33","5,33","6.91","6,91","4.40","4,40","14.00","14,00","28.55","28,55"]:
    hits=[t for t in allt if val in t]
    if hits: print("RECHERCHE '%s': %s" % (val, hits[:10]))
