# -*- coding: utf-8 -*-
"""Detecte les ronds-points (polylignes fermees circulaires) dans les calques voirie."""
import json, math, os
BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
for name in ["topo_2D.json", "topo_3D_new.json"]:
    d = json.load(open(os.path.join(BASE, name), encoding="utf-8"))
    print("=" * 70)
    print(name)
    cands = []
    for e in d["entities"]:
        if "ROUTES" not in e["layer"].upper():
            continue
        pts = e.get("pts") or []
        if len(pts) < 8:
            continue
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        cx = sum(xs)/len(xs); cy = sum(ys)/len(ys)
        rs = [math.hypot(x-cx, y-cy) for x, y in zip(xs, ys)]
        rmin, rmax = min(rs), max(rs)
        if rmax < 1: continue
        ratio = rmin/rmax
        closed = math.hypot(xs[0]-xs[-1], ys[0]-ys[-1]) < max(2.0, rmax*0.15)
        if ratio > 0.6 and closed:
            cands.append((round(rmax,1), round(ratio,2), len(pts), e["layer"],
                          round(cx,1), round(cy,1), round(sum(p[2] for p in pts)/len(pts),2)))
    print("  candidats ronds-points:", len(cands))
    for c in sorted(cands, reverse=True)[:25]:
        print("   R=%6.1f m rg=%s n=%3d %-24s centre=(%7.1f,%7.1f) Z=%5.2f" % c)
