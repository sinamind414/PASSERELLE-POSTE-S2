# -*- coding: utf-8 -*-
"""Comparaison des 3 nouveaux levés avec le projet S2."""
import json, os
BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"

# points cles du projet (repere plan de masse / DXF initial)
PTS = {
 "Poste S2 / P1": (81.83, 27.14),
 "P6": (81.50, 84.94),
 "P12 demi-tour": (143.39, 93.10),
 "P15": (117.32, 100.28),
 "Stade (Google)": (59.96, 214.64),
}
FILES = [
 ("Original Desktop", os.path.join(BASE, "topo_entities.json")),
 ("CCDFE5 (2,5 Mo)", os.path.join(BASE, "topo_CCDFE5.json")),
 ("F85FE7 (934 Ko)", os.path.join(BASE, "topo_F85FE7.json")),
 ("MNT 1m", os.path.join(BASE, "mnt_1m.json")),
]
for name, path in FILES:
    d = json.load(open(path, encoding="utf-8"))
    ents = d["entities"]
    b = d["bbox"]
    print("=" * 74)
    print(name)
    print("  BBOX X %.2f..%.2f  Y %.2f..%.2f  Z %.2f..%.2f" % (
        b["min"][0], b["max"][0], b["min"][1], b["max"][1], b["min"][2], b["max"][2]))
    # niveaux de contour
    lv = {}
    for e in ents:
        if "COURBES" in e["layer"].upper():
            for p in e["pts"]:
                z = round(p[2], 1)
                lv[z] = lv.get(z, 0) + 1
    if lv:
        print("  Niveaux:", sorted(lv)[:30])
    # couverture des points cles
    cov = []
    for pn, (x, y) in PTS.items():
        inside = b["min"][0] <= x <= b["max"][0] and b["min"][1] <= y <= b["max"][1]
        cov.append("%s:%s" % (pn, "OUI" if inside else "NON"))
    print("  Couverture:", " | ".join(cov))
    # couches
    layers = {}
    for e in ents:
        layers[e["layer"]] = layers.get(e["layer"], 0) + 1
    print("  Couches:", ", ".join("%s(%d)" % (k, v) for k, v in sorted(layers.items())))
