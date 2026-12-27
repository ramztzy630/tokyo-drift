"""Potong satu zona dari data Overture Maps yang sudah diunduh: python ambil_zona.py <building.parquet> <segment.parquet> <lon> <lat> <putar derajat> <radius m> <keluar.pkl>
Hasil dalam meter, (0,0) di titik pusat, y = utara (setelah diputar supaya kisi jalan sejajar sumbu)."""
import sys, math, pickle, pyarrow.parquet as pq, pyarrow.compute as pc; from shapely import from_wkb, affinity
B, S, lon, lat, put, R, OUT = sys.argv[1:]; lon, lat, put, R = float(lon), float(lat), float(put), float(R); kx, ky = 111320 * math.cos(math.radians(lat)), 110950
def baca(f, kol):
    t = pq.read_table(f, columns=kol + ['bbox', 'geometry']); b = t['bbox'].combine_chunks(); q = lambda c: pc.struct_field(b, c); rx, ry = R / kx, R / ky
    return t.filter(pc.and_(pc.and_(pc.less(q('xmin'), lon + rx), pc.greater(q('xmax'), lon - rx)), pc.and_(pc.less(q('ymin'), lat + ry), pc.greater(q('ymax'), lat - ry)))).to_pylist()
proj = lambda g: affinity.rotate(affinity.affine_transform(g, [kx, 0, 0, ky, -lon * kx, -lat * ky]), put, origin=(0, 0)); nama = lambda r: (r['names'] or {}).get('primary')
flag = lambda r: sorted({v for f in (r['road_flags'] or []) for v in (f.get('values') or [])})
D = dict(building=[dict(g=proj(from_wkb(r['geometry'])), n=nama(r), h=r['height'], fl=r['num_floors']) for r in baca(B, ['height', 'num_floors', 'names'])], segment=[dict(g=proj(from_wkb(r['geometry'])), n=nama(r), c=r['class'], s=r['subtype'], fl=flag(r)) for r in baca(S, ['subtype', 'class', 'names', 'road_flags'])])
pickle.dump(D, open(OUT, 'wb')); print({k: len(v) for k, v in D.items()})
