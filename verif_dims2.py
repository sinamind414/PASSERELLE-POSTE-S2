# -*- coding: utf-8 -*-
"""Calcule les valeurs des DIMENSION et identifie leur nature."""
import math, collections
f = r"C:\Users\zakaria\Downloads\plan d'implantation des fonations avec passerrelle.dxf"
lines = open(f, encoding="cp1252", errors="replace").read().splitlines()
groups=[]; i=0
while i < len(lines)-1:
    try: c=int(lines[i].strip())
    except: i+=2; continue
    groups.append((c, lines[i+1].strip())); i+=2

dims=[]; cur=None
for c,v in groups:
    if c==0:
        if cur: dims.append(cur)
        cur={"type":v,"d":{}}
    elif cur is not None: cur["d"].setdefault(c,[]).append(v)
if cur: dims.append(cur)
D=[e for e in dims if e["type"]=="DIMENSION"]

O=(732659.0,782644.2); TH=math.radians(-26.30)
UA=(math.cos(TH),math.sin(TH))
def s(x,y): return (x-O[0])*UA[0]+(y-O[1])*UA[1]

print("=== DIMENSIONS — valeur calculee et attribution ===")
for e in D:
    d=e["d"]
    x1=float(d.get(13,[0])[0]); x2=float(d.get(14,[0])[0])
    y1=float(d.get(23,[0])[0]); y2=float(d.get(24,[0])[0])
    L=math.hypot(x2-x1,y2-y1)
    s1=s(x1,y1); s2=s(x2,y2)
    typ=d.get(70,["0"])[0]
    if L>0.5:
        print("  def=%-7s L=%7.3f m | s=%.2f..%.2f (long=%5.2f) | type=%s" % (
            d.get(2,[""])[0], L, s1, s2, s2-s1, typ))
