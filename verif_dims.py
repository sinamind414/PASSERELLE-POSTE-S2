# -*- coding: utf-8 -*-
"""Décode les entités DIMENSION du plan ENCC."""
import re, collections
f = r"C:\Users\zakaria\Downloads\plan d'implantation des fonations avec passerrelle.dxf"
lines = open(f, encoding="cp1252", errors="replace").read().splitlines()

# taper les groupes
groups=[]
i=0
while i < len(lines)-1:
    try: c=int(lines[i].strip())
    except: i+=2; continue
    groups.append((c, lines[i+1].strip())); i+=2

# extraire DIMENSION : texte de cote (code 1), definitions (code 2), points
dims=[]; cur=None
for c,v in groups:
    if c==0:
        if cur: dims.append(cur)
        cur={"type":v,"d":{}}
    elif cur is not None:
        cur["d"].setdefault(c,[]).append(v)
if cur: dims.append(cur)

D=[e for e in dims if e["type"]=="DIMENSION"]
print("DIMENSION entities:", len(D))
for e in D[:30]:
    d=e["d"]
    txt=d.get(1,[""])[0]
    p1=d.get(13,[None])[0]; p2=d.get(14,[None])[0]
    print("  texte='%s' def=%s p13=%s p14=%s" % (txt, d.get(2,[""])[0], p1, p2))
