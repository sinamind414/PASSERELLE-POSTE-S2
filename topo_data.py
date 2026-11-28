# -*- coding: utf-8 -*-
"""Reconstruit les polylignes (POLYLINE + VERTEX) du levé topo depuis le JSON."""
import json, os
BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
data = json.load(open(os.path.join(BASE, "topo_entities.json"), encoding="utf-8"))
ents = data['entities']

LAYERS = ['TPX_RELIEF_COURBES_NIVEAU', 'TPX_ROUTES_CONTOURS',
          'TPX_ROUTES_AXES', 'TPX_VOIES_FERREES_AXES']

result = {}
for lay in LAYERS:
    polylines = []
    cur = None
    for e in ents:
        if e['layer'] != lay:
            continue
        if e['type'] == 'POLYLINE':
            if cur and len(cur['pts']) >= 2:
                polylines.append(cur)
            cur = {'layer': lay, 'pts': []}
        elif e['type'] == 'VERTEX':
            if cur is not None and e['pts']:
                cur['pts'].append(e['pts'][0])
        elif e['type'] in ('LINE', 'LWPOLYLINE'):
            if e['pts']:
                polylines.append({'layer': lay, 'pts': e['pts']})
    if cur and len(cur['pts']) >= 2:
        polylines.append(cur)
    result[lay] = polylines
    zs = [p[2] for pl in polylines for p in pl['pts']]
    print("%-32s %3d polylignes | Z %s..%s" % (
        lay, len(polylines), round(min(zs),2) if zs else '-', round(max(zs),2) if zs else '-'))
    for pl in polylines[:3]:
        print("    ex: npts=%d  premier=%s" % (len(pl['pts']), [round(v,2) for v in pl['pts'][0]]))

with open(os.path.join(BASE, "topo_polylines.json"), 'w', encoding='utf-8') as f:
    json.dump(result, f)
print("Ecrit topo_polylines.json")