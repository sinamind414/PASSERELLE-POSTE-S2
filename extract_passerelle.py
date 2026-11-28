# -*- coding: utf-8 -*-
"""Extrait du plan de masse les INSERT de la vraie passerelle (appuis + garde-corps)."""
import json, math
DXF = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2\passerelle -Plan Masse2.dxf"
OUT = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2\passerelle_reelle.json"

lines = open(DXF, encoding='latin-1', errors='replace').read().splitlines()
recs = []
for i in range(0, len(lines)-1, 2):
    try: c = int(lines[i].strip())
    except ValueError: continue
    recs.append((c, lines[i+1]))

inserts = []
cur = None
for c, v in recs:
    if c == 0:
        if cur and cur.get('type') == 'INSERT': inserts.append(cur)
        cur = {'type': v}
        continue
    if cur is not None:
        if c == 2: cur['block'] = v
        elif c == 10: cur['x'] = v
        elif c == 20: cur['y'] = v
        elif c == 30: cur['z'] = v
        elif c == 50: cur['rot'] = v
        elif c in (41,42,43): cur.setdefault('scale',{})[c]=v
if cur and cur.get('type')=='INSERT': inserts.append(cur)

def F(v, d=0.0):
    try: return float(v)
    except: return d

supports = []
railings = []
for i in inserts:
    b = i.get('block','')
    bu = b.upper().replace('É','E')
    x, y, z = F(i.get('x')), F(i.get('y')), F(i.get('z'))
    rot = F(i.get('rot'))
    if ('POTEAU_BETON_-_CARRE_-_75' in bu) or ('POTEAU_BETON_-_CARRE_-_30' in bu):
        supports.append({'block': b, 'x': x, 'y': y, 'z': z, 'rot': rot})
    elif 'GARDE-CORPS' in bu:
        railings.append({'block': b, 'x': x, 'y': y, 'z': z, 'rot': rot})

supports.sort(key=lambda s: (s['block'], s['x']))
print("SUPPORTS reels (POTEAU 750..75A) =", len(supports))
for s in supports:
    print("  %-42s X=%8.2f Y=%8.2f rot=%7.2f" % (s['block'][:42], s['x'], s['y'], s['rot']))

print("GARDE-CORPS =", len(railings))
if railings:
    print("  BBOX X %.2f..%.2f Y %.2f..%.2f" % (
        min(r['x'] for r in railings), max(r['x'] for r in railings),
        min(r['y'] for r in railings), max(r['y'] for r in railings)))
    # rotations les plus frequentes = axes du tablier
    from collections import Counter
    c = Counter(round(r['rot']/5)*5 for r in railings)
    print("  Rotations frequentes:", c.most_common(10))

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump({'supports': supports, 'railings': railings}, f)
print("Ecrit", OUT)