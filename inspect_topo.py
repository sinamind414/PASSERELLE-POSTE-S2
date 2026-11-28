# -*- coding: utf-8 -*-
"""Inspection ciblee des deux JSON extraits des DXF."""
import json, os
BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"

topo = json.load(open(os.path.join(BASE, "topo_entities.json"), encoding="utf-8"))
pas = json.load(open(os.path.join(BASE, "passerelle_entities.json"), encoding="utf-8"))

print("### TOPO — courbes de niveau (polylignes) ###")
for e in topo['entities']:
    if e['layer'] == 'TPX_RELIEF_COURBES_NIVEAU' and e['pts']:
        zs = [p[2] for p in e['pts']]
        xs = [p[0] for p in e['pts']]; ys = [p[1] for p in e['pts']]
        print("  POLYLINE npts=%3d Z=%.2f..%.2f  X=%.1f..%.1f Y=%.1f..%.1f" % (
            len(e['pts']), min(zs), max(zs), min(xs), max(xs), min(ys), max(ys)))
print("### TOPO — etiquettes de niveau ###")
for e in topo['entities']:
    if e['layer'] == 'TPX_RELIEF_COURBES_NIVEAU_TEXTE':
        print("  TEXTE:", repr(e['text']), "pt", [round(v,2) for v in e['pts'][0]] if e['pts'] else None)

print("### TOPO — axes routes / voie ferree (exemples) ###")
for lay in ['TPX_ROUTES_AXES', 'TPX_VOIES_FERREES_AXES']:
    cnt = 0
    for e in topo['entities']:
        if e['layer'] == lay and len(e['pts']) >= 2:
            xs=[p[0] for p in e['pts']]; ys=[p[1] for p in e['pts']]; zs=[p[2] for p in e['pts']]
            print("  %-28s npts=%3d X=%.1f..%.1f Y=%.1f..%.1f Z=%.1f..%.1f" % (
                lay[:28], len(e['pts']), min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
            cnt += 1
            if cnt >= 6: break

print("### PLAN MASSE — reperes P1..P15 (textes) ###")
import re
found = []
for e in pas['entities']:
    t = e.get('text')
    if t and re.fullmatch(r'P\s*1[0-5]?|P[1-9]', str(t).strip()):
        found.append((str(t).strip(), e['layer'], [round(v,2) for v in e['pts'][0]] if e['pts'] else None))
for f in sorted(set(found)):
    print("  ", f)

print("### PLAN MASSE — reperes AXE / POTEAU (textes contenant P ou 750) ###")
seen = 0
for e in pas['entities']:
    t = str(e.get('text') or '')
    if ('POTEAU' in t.upper() or 'AXE' in t.upper() or '750' in t) and len(t) < 60:
        print("  ", repr(t), e['layer'], [round(v,2) for v in e['pts'][0]] if e['pts'] else None)
        seen += 1
        if seen >= 25: break

print("### PLAN MASSE — reseaux (polylignes) ###")
for lay in ['HY-_42P-BRUT_SPM','E_CABLE_ELECTRIQUE_30_KV','PROJET_REHABILITATION_RGG3',
            'EAU_-_UDE_RIZ','FIBRE_OPTIQUE','EAU-DRE','CABLES_ELECTRIQUES_BASE_TE',
            'LEVE_TOPOGRAPHIQUE_ARZEW_0','LEVE_TOPOGRAPHIQUE_ARZEW_S']:
    es = [e for e in pas['entities'] if e['layer'] == lay]
    print("  %-40s %d entites" % (lay[:40], len(es)))
    for e in es[:6]:
        if e['pts']:
            xs=[p[0] for p in e['pts']]; ys=[p[1] for p in e['pts']]
            print("      %-8s npts=%3d X=%.2f..%.2f Y=%.2f..%.2f" % (
                e['type'], len(e['pts']), min(xs), max(xs), min(ys), max(ys)))