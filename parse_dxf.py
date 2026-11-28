# -*- coding: utf-8 -*-
"""
Parseur DXF binaire (AC1024 / R2010) — autonome, sans dependance.
Extrait les entites (type, couche, points) et sort un resume + JSON.
Classification des codes de groupe portee depuis libdxfrw (dxfcode.h).
"""
import struct
import json
import sys
import os

DXF = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\zakaria\Desktop\topoexport_3D_modeling.dxf"
OUT_JSON = sys.argv[2] if len(sys.argv) > 2 else r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2\topo_entities.json"

# --- Table de classification (code de groupe -> kind) ---
RANGES = [
    (0, 9, 'str'), (10, 59, 'dbl'), (60, 79, 'i16'), (80, 89, 'str'),
    (90, 99, 'i32'), (100, 109, 'str'), (110, 149, 'dbl'), (150, 159, 'str'),
    (160, 169, 'i64'), (170, 179, 'i16'), (180, 209, 'str'), (210, 259, 'dbl'),
    (260, 269, 'i32'), (270, 289, 'i16'), (290, 299, 'bln'), (300, 309, 'str'),
    (310, 319, 'bin'), (320, 369, 'str'), (370, 389, 'i16'), (390, 399, 'str'),
    (400, 409, 'i16'), (410, 419, 'str'), (420, 429, 'i32'), (430, 439, 'str'),
    (440, 459, 'i32'), (460, 469, 'dbl'), (470, 481, 'str'), (482, 998, 'unk'),
    (999, 1003, 'str'), (1004, 1004, 'bin'), (1005, 1008, 'str'),
    (1009, 1059, 'dbl'), (1060, 1070, 'i16'), (1071, 1071, 'i32'),
]


def kind_of(code):
    for lo, hi, k in RANGES:
        if lo <= code <= hi:
            return k
    return 'unk'


def main():
    with open(DXF, 'rb') as f:
        data = f.read()
    # En-tete : "AutoCAD Binary DXF\r\n\x1a\x00" (22 octets)
    sentinel = b"AutoCAD Binary DXF\r\n\x1a\x00"
    if not data.startswith(sentinel):
        # tolere variantes
        idx = data.find(b"AutoCAD Binary DXF")
        if idx < 0:
            print("ERREUR: en-tete DXF binaire introuvable")
            return 1
        pos = idx + len(b"AutoCAD Binary DXF")
        # avance jusqu'a \x1a\x00
        while pos < len(data) and data[pos] not in (0x1a,):
            pos += 1
        pos += 2  # saute \x1a \x00
    else:
        pos = len(sentinel)

    n = len(data)
    records = []
    guard = 0
    while pos + 2 <= n:
        guard += 1
        if guard > 5_000_000:
            print("GARDE: trop d'enregistrements, arret")
            break
        code = struct.unpack_from('<h', data, pos)[0]
        pos += 2
        k = kind_of(code)
        try:
            if k == 'str':
                end = data.index(b'\x00', pos)
                val = data[pos:end].decode('latin-1')
                pos = end + 1
            elif k == 'dbl':
                val = struct.unpack_from('<d', data, pos)[0]; pos += 8
            elif k == 'i16':
                val = struct.unpack_from('<h', data, pos)[0]; pos += 2
            elif k == 'i32':
                val = struct.unpack_from('<i', data, pos)[0]; pos += 4
            elif k == 'i64':
                val = struct.unpack_from('<q', data, pos)[0]; pos += 8
            elif k == 'bln':
                val = data[pos]; pos += 1
            elif k == 'bin':
                ln = data[pos]; pos += 1
                val = data[pos:pos + ln]; pos += ln
            else:  # unk -> arret prudent
                print("ERREUR: code inconnu %d a l'offset %d" % (code, pos))
                break
        except Exception as e:
            print("ERREUR lecture code %d offset %d: %s" % (code, pos, e))
            break
        records.append((code, val))

    print("Total enregistrements =", len(records))

    # --- Decoupage en entites (section ENTITIES) ---
    # On parcourt: code 0 == 'SECTION' puis code 2 == 'ENTITIES' ...
    entities = []
    i = 0
    N = len(records)
    in_entities = False
    cur = None
    while i < N:
        code, val = records[i]
        if code == 0 and val == 'SECTION':
            in_entities = False
            cur = None
            i += 1
            continue
        if code == 0 and val == 'ENDSEC':
            if cur is not None:
                entities.append(cur); cur = None
            in_entities = False
            i += 1
            continue
        if code == 2 and in_entities is False and i + 1 < N and records[i-1][0] == 0:
            # nom de section
            pass
        if code == 0 and val not in ('SECTION', 'ENDSEC'):
            # debut d'une nouvelle entite
            if cur is not None:
                entities.append(cur)
            cur = {'type': val, 'attrs': []}
            i += 1
            continue
        if cur is not None:
            cur['attrs'].append((code, val))
        i += 1
    if cur is not None:
        entities.append(cur)

    # Filtrer: ne garder que les entites de la section ENTITIES
    # (on a garde toutes les entites; les tables/blocks ont des types differents
    #  mais on ne garde que les types geometriques courants)
    GEOM = {'LINE', 'LWPOLYLINE', 'POLYLINE', 'VERTEX', 'POINT', '3DFACE',
            'CIRCLE', 'ARC', 'TEXT', 'MTEXT', 'SPLINE', 'ELLIPSE', 'HATCH',
            'SOLID', 'INSERT', 'SEQEND', 'ATTRIB', 'ATTDEF', 'DIMENSION',
            'LEADER', 'MLINE', 'RAY', 'XLINE'}
    geom = [e for e in entities if e['type'] in GEOM]

    def layer_of(e):
        for c, v in e['attrs']:
            if c == 8:
                return v
        return '(0)'

    def points_of(e):
        """Retourne la liste ordonnee de points (x,y,z) selon le type."""
        t = e['type']
        A = e['attrs']
        pts = []
        if t == 'LINE':
            x = y = z = None
            for c, v in A:
                if c == 10: x = v
                elif c == 20: y = v
                elif c == 30: z = v
                elif c == 11:
                    if None not in (x, y): pts.append((x, y, z or 0.0))
                    x = v; y = None; z = None
            if x is not None:
                pts.append((x, y or 0.0, z or 0.0))
        elif t in ('LWPOLYLINE',):
            x = None; y = None
            for c, v in A:
                if c == 10: x = v
                elif c == 20:
                    if x is not None: pts.append((x, v, 0.0)); x = None
        elif t in ('POLYLINE',):
            pass  # les VERTEX suivent
        elif t == 'VERTEX':
            x = y = z = None
            for c, v in A:
                if c == 10: x = v
                elif c == 20: y = v
                elif c == 30: z = v
            if x is not None: pts.append((x, y or 0.0, z or 0.0))
        elif t in ('POINT', '3DFACE', 'CIRCLE', 'ARC', 'ELLIPSE'):
            x = y = z = None
            for c, v in A:
                if c == 10: x = v
                elif c == 20: y = v
                elif c == 30: z = v
            if x is not None: pts.append((x, y or 0.0, z or 0.0))
            if t in ('3DFACE',):
                x = y = z = None
                for c, v in A:
                    if c == 11: x = v
                    elif c == 21: y = v
                    elif c == 31: z = v
                if x is not None: pts.append((x, y or 0.0, z or 0.0))
        elif t in ('TEXT', 'MTEXT', 'INSERT', 'DIMENSION', 'LEADER'):
            x = y = z = None
            for c, v in A:
                if c == 10: x = v
                elif c == 20: y = v
                elif c == 30: z = v
            if x is not None: pts.append((x, y or 0.0, z or 0.0))
        elif t == 'SPLINE':
            x = y = None
            for c, v in A:
                if c == 10: x = v
                elif c == 20:
                    if x is not None: pts.append((x, v, 0.0)); x = None
        return pts

    # Stats par couche
    stats = {}
    allpts = []
    out_entities = []
    for e in geom:
        lay = layer_of(e)
        pts = points_of(e)
        st = stats.setdefault(lay, {'count': 0, 'mn': [1e18]*3, 'mx': [-1e18]*3, 'types': {}})
        st['count'] += 1
        st['types'][e['type']] = st['types'].get(e['type'], 0) + 1
        for p in pts:
            for k in range(3):
                st['mn'][k] = min(st['mn'][k], p[k]); st['mx'][k] = max(st['mx'][k], p[k])
                allpts.append(p)
        # texte
        txt = None
        for c, v in e['attrs']:
            if c in (1, 3) and isinstance(v, str):
                txt = v; break
        out_entities.append({'type': e['type'], 'layer': lay, 'npts': len(pts),
                             'pts': pts, 'text': txt})

    # Bbox globale
    if allpts:
        gmn = [min(p[k] for p in allpts) for k in range(3)]
        gmx = [max(p[k] for p in allpts) for k in range(3)]
    else:
        gmn = gmx = [0, 0, 0]

    print("=" * 72)
    print("ENTITES GEOMETRIQUES =", len(geom))
    print("BBOX GLOBALE min=(%.3f, %.3f, %.3f) max=(%.3f, %.3f, %.3f)" % (*gmn, *gmx))
    print("DIMENSIONS = (%.3f, %.3f, %.3f)" % (gmx[0]-gmn[0], gmx[1]-gmn[1], gmx[2]-gmn[2]))
    print("=" * 72)
    print("COUCHES : compte | types | bbox")
    for lay in sorted(stats):
        s = stats[lay]
        print("%-40s %5d | %-28s | (%.2f,%.2f,%.2f)-(%.2f,%.2f,%.2f)" % (
            lay[:40], s['count'], str(s['types'])[:28],
            s['mn'][0], s['mn'][1], s['mn'][2], s['mx'][0], s['mx'][1], s['mx'][2]))

    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump({'bbox': {'min': gmn, 'max': gmx}, 'layers': stats,
                   'entities': out_entities}, f, ensure_ascii=False)
    print("JSON ecrit :", OUT_JSON, "(%d entites)" % len(out_entities))
    return 0


if __name__ == '__main__':
    sys.exit(main())