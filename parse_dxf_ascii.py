# -*- coding: utf-8 -*-
"""Parseur DXF ASCII (R14) — extrait couches + entites + points. Sans dependance."""
import sys
import json

DXF = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else None

with open(DXF, 'r', encoding='latin-1', errors='replace') as f:
    raw = f.read().splitlines()

# Appariement code/valeur (lignes paires)
records = []
for i in range(0, len(raw) - 1, 2):
    cs = raw[i].strip()
    try:
        code = int(cs)
    except ValueError:
        # reprise eventuelle
        continue
    records.append((code, raw[i + 1]))

print("Enregistrements =", len(records))

# Decoupage entites (section ENTITIES)
entities = []
cur = None
in_ent = False
i = 0
N = len(records)
while i < N:
    code, val = records[i]
    if code == 0 and val == 'SECTION':
        in_ent = False; cur = None; i += 1; continue
    if code == 0 and val == 'ENDSEC':
        if cur: entities.append(cur); cur = None
        in_ent = False; i += 1; continue
    if code == 2 and i >= 1 and records[i-1][0] == 0 and records[i-1][1] == 'SECTION':
        in_ent = (val.strip() == 'ENTITIES'); i += 1; continue
    if code == 0:
        if cur: entities.append(cur)
        cur = {'type': val, 'attrs': []}
        i += 1; continue
    if cur is not None:
        cur['attrs'].append((code, val))
    i += 1
if cur: entities.append(cur)

GEOM = {'LINE','LWPOLYLINE','POLYLINE','VERTEX','POINT','3DFACE','CIRCLE','ARC',
        'TEXT','MTEXT','SPLINE','ELLIPSE','HATCH','SOLID','INSERT','SEQEND',
        'ATTRIB','ATTDEF','DIMENSION','LEADER','MLINE','RAY','XLINE'}
geom = [e for e in entities if e['type'] in GEOM]
print("Entites geometriques =", len(geom))

def layer_of(e):
    for c, v in e['attrs']:
        if c == 8: return v
    return '(0)'

def F(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None

def pts_of(e):
    t = e['type']; A = e['attrs']; pts = []
    def grab(codes):
        x=y=z=None
        for c,v in A:
            if c==codes[0]: x=F(v)
            elif c==codes[1]: y=F(v)
            elif c==codes[2]: z=F(v)
        return x,y,z
    if t=='LINE':
        x,y,z=grab((10,20,30))
        if x is not None: pts.append((x,y or 0.0,z or 0.0))
        x,y,z=grab((11,21,31))
        if x is not None: pts.append((x,y or 0.0,z or 0.0))
    elif t=='LWPOLYLINE':
        x=None
        for c,v in A:
            if c==10: x=F(v)
            elif c==20 and x is not None: pts.append((x,F(v) or 0.0,0.0)); x=None
    elif t=='VERTEX':
        x,y,z=grab((10,20,30))
        if x is not None: pts.append((x,y or 0.0,z or 0.0))
    elif t in ('POINT','3DFACE','CIRCLE','ARC','ELLIPSE','TEXT','MTEXT','INSERT','DIMENSION','LEADER'):
        x,y,z=grab((10,20,30))
        if x is not None: pts.append((x,y or 0.0,z or 0.0))
        if t=='3DFACE':
            x,y,z=grab((11,21,31))
            if x is not None: pts.append((x,y or 0.0,z or 0.0))
    elif t=='SPLINE':
        x=None
        for c,v in A:
            if c==10: x=F(v)
            elif c==20 and x is not None: pts.append((x,F(v) or 0.0,0.0)); x=None
    return pts

stats={}; allpts=[]; out=[]
for e in geom:
    lay=layer_of(e); pts=pts_of(e)
    s=stats.setdefault(lay,{'count':0,'mn':[1e18]*3,'mx':[-1e18]*3,'types':{}})
    s['count']+=1; s['types'][e['type']]=s['types'].get(e['type'],0)+1
    for p in pts:
        for k in range(3):
            s['mn'][k]=min(s['mn'][k],p[k]); s['mx'][k]=max(s['mx'][k],p[k])
        allpts.append(p)
    txt=None
    for c,v in e['attrs']:
        if c in (1,3) and isinstance(v,str): txt=v; break
    out.append({'type':e['type'],'layer':lay,'npts':len(pts),'pts':pts,'text':txt})

if allpts:
    gmn=[min(p[k] for p in allpts) for k in range(3)]
    gmx=[max(p[k] for p in allpts) for k in range(3)]
else:
    gmn=gmx=[0,0,0]
print("BBOX min=(%.3f,%.3f,%.3f) max=(%.3f,%.3f,%.3f)"%(*gmn,*gmx))
print("="*72)
for lay in sorted(stats):
    s=stats[lay]
    print("%-45s %5d | (%.2f,%.2f)-(%.2f,%.2f)"%(lay[:45],s['count'],s['mn'][0],s['mn'][1],s['mx'][0],s['mx'][1]))
if OUT:
    with open(OUT,'w',encoding='utf-8') as f:
        json.dump({'bbox':{'min':gmn,'max':gmx},'layers':stats,'entities':out},f,ensure_ascii=False)
    print("JSON ecrit:",OUT,"(%d entites)"%len(out))