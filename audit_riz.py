# -*- coding: utf-8 -*-
import json, os, collections, math
B = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
d = json.load(open(os.path.join(B, "riz_26112026.json"), encoding="utf-8"))
lay = collections.Counter(e["layer"] for e in d["entities"])
print("=== TOUTES LES COUCHES (%d) ===" % len(lay))
for k, v in sorted(lay.items()):
    print("  %-50s %d" % (k[:50], v))
# bbox par couche pour les reseaux
print("\n=== RESEAUX (bbox) ===")
for k in sorted(lay):
    ku = k.upper()
    if any(s in ku for s in ["HY-", "RGG3", "30KV", "EAU", "FIBRE", "F.O", "GAZ", "HT", "BUSE", "INCENDIE", "CABLE", "FOSS"]):
        pts = [p for e in d["entities"] if e["layer"] == k for p in e["pts"]]
        if pts:
            xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; zs=[p[2] for p in pts]
            print("  %-46s X %.1f..%.1f Y %.1f..%.1f Z %.2f..%.2f" % (
                k[:46], min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))