# -*- coding: utf-8 -*-
import json, os, re, math, collections
B = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
plan = json.load(open(os.path.join(B, "plan_fondations.json"), encoding="utf-8"))
prof = json.load(open(os.path.join(B, "profil_long.json"), encoding="utf-8"))

print("=== SEMELLES (blocs/entites nommees T/RS/RN/DT) ===")
pat = re.compile(r'^(T\d{2}|RS\d{2}|RN\d{2}|DT\d{2})$', re.I)
sem = collections.Counter()
for e in plan["entities"]:
    t = str(e.get("text") or "").strip()
    if pat.match(t):
        sem[t.upper()] += 1
print("codes semelles detectes:", len(sem), sorted(sem)[:40])

print("\n=== calques plan (reseaux) ===")
lay = collections.Counter(e["layer"] for e in plan["entities"])
for k, v in sorted(lay.items()):
    if any(s in k.upper() for s in ["HY-", "RGG3", "30KV", "EAU", "FIBRE", "FO", "GAZ", "HT", "BUSE", "INCENDIE", "CABLE"]):
        print("  %-45s %d" % (k[:45], v))

print("\n=== profil en long : polylignes ===")
pl = [e for e in prof["entities"] if e["type"] in ("POLYLINE", "LWPOLYLINE") or (e["type"] == "VERTEX")]
print("vertices:", len([e for e in prof["entities"] if e["type"] == "VERTEX"]))
zs = sorted(set(round(p[2], 2) for e in prof["entities"] for p in e["pts"] if p[2]))
print("Z distincts:", zs[:20], "...", zs[-5:] if len(zs) > 5 else "")
xs = [p[0] for e in prof["entities"] for p in e["pts"]]
print("X range profil:", round(min(xs), 2), round(max(xs), 2))