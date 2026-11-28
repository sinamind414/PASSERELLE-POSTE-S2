# -*- coding: utf-8 -*-
"""Liste les blocs INSERT du plan de masse et leurs positions réelles."""
import re, collections
DXF = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2\passerelle -Plan Masse2.dxf"
lines = open(DXF, encoding='latin-1', errors='replace').read().splitlines()
recs = []
for i in range(0, len(lines)-1, 2):
    try: c = int(lines[i].strip())
    except ValueError: continue
    recs.append((c, lines[i+1]))

# Entites INSERT : bloc (code 2), insertion 10/20/30, rotation 50, echelle 41/42/43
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

print("Total INSERT =", len(inserts))
cnt = collections.Counter(i.get('block','?') for i in inserts)
print("Blocs les plus frequents:")
for b, n in cnt.most_common(40):
    print("  %5d  %s" % (n, b[:70]))
print("="*70)
KEY = ('GARDE','POTEAU','PASSEREL','PASERREL','TABLIER','RAMPE','PIER','LISSE',
       'TRUSS','CORPS','750','TRAVEE','APPUI','SEMELLE')
def F(v):
    try: return float(v)
    except: return None
sel = [i for i in inserts if any(k in i.get('block','').upper() for k in KEY)]
print("INSERT passerelle-related =", len(sel))
xs=[F(i['x']) for i in sel if F(i['x']) is not None]
ys=[F(i['y']) for i in sel if F(i['y']) is not None]
if xs and ys:
    print("BBOX X %.2f..%.2f  Y %.2f..%.2f" % (min(xs),max(xs),min(ys),max(ys)))
for i in sel[:40]:
    print("  %-42s X=%s Y=%s Z=%s rot=%s" % (
        i.get('block','?')[:42], i.get('x'), i.get('y'), i.get('z','-'), i.get('rot','-')))

# Definitions de blocs: noms uniques
blocks = set()
in_block = False
for c, v in recs:
    if c == 0 and v == 'BLOCK': in_block = True
    elif c == 0 and v == 'ENDBLK': in_block = False
    elif in_block and c == 2: blocks.add(v)
print("="*70)
print("NB definitions de blocs =", len(blocks))
for b in sorted(blocks):
    if any(k in b.upper() for k in KEY):
        print("  BLOC:", b[:80])