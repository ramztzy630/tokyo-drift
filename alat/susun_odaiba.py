"""Rapikan data Odaiba jadi sumbu jalan tunggal: python alat/susun_odaiba.py <mentah.pkl> <keluar.pkl>
Jalan kembar di OSM (dua arah terpisah) digabung jadi satu sumbu; gedung tetap dari Overture. Satuan meter asli, y = utara; angka di bawah skala game (x .62, z = -utara)."""
import pickle, sys; from shapely.geometry import LineString, Polygon
D = pickle.load(open(sys.argv[1], 'rb')); K = .62; d = lambda P: LineString([(x / K, -z / K) for x, z in P])
J = {('台場青海線', 'secondary'): [[(-364, 251), (-364, 60), (-364, -80), (-360, -104), (-346, -119), (-322, -124), (-231, -125)], [(-231, -125), (-14, -127)], [(-14, -127), (122, -127.5)], [(122, -127.5), (258, -128)], [(258, -128), (300, -131), (345, -143)]],
     ('海浜通り', 'tertiary'): [[(-360, -104), (-369, -140), (-370, -172), (-364, -190), (-350, -199), (-325, -201), (-231, -200.5)], [(-231, -200.5), (-14, -203)], [(-14, -203), (122, -204)], [(122, -204), (240, -205), (256, -200), (264, -186), (262, -160), (258, -128)]],
     ('東京湾岸道路', 'trunk'): [[(-430, 15.6), (-364, 5), (-231, -20), (-185, -26), (-100, -29), (-14, -31)], [(-14, -31), (258, -34)], [(258, -34), (345, -35.5)], [(345, -35.5), (430, -37)]],
     ('夢の大橋通り', 'primary'): [[(-14, -203), (-14, -127)], [(-14, -127), (-14, -31)], [(-14, -31), (-14, 85)], [(-14, 85), (-28, 150), (-56, 248)]],
     ('台場一号', 'tertiary'): [[(-231, -200.5), (-231, -125)], [(-231, -125), (-231, -20)], [(122, -204), (122, -127.5)], [(258, -128), (258, -34)]],
     ('有明通り', 'primary'): [[(345, -310), (345, -143)], [(345, -143), (345, -35.5)], [(345, -35.5), (345, 85)], [(345, 85), (345, 244)]],
     ('補助308号線', 'secondary'): [[(-364, 251), (-56, 248)], [(-56, 248), (110, 245), (345, 244)]],
     ('青海広場通り', 'tertiary'): [[(-14, 85), (100, 85)], [(300, 85), (345, 85)], [(345, 85), (432, 85)]]}
seg = [dict(g=d(P), n=n, c=c, s='road', fl=[]) for (n, c), L in J.items() for P in L]; T = {'ヒルトン東京お台場': 52, 'グランドニッコー東京': 98, 'アクアシティお台場': 26, 'デックス東京ビーチ': 26, 'トレードピアお台場': 82, '台場フロンティアビル': 76, 'サントリービル': 44}
B = []
for b in D['building']:
    c = b['g'].centroid; x, z = c.x * K, -c.y * K; n = b['n'] or ''
    if n == 'FCGビル' or b['g'].area * K * K < 40: continue
    h = next((v for k, v in T.items() if n.startswith(k[:6])), b['h'])
    if n.startswith('ダイバーシティ'): h = {27: 24, 14: 27, 71: 62}.get(round(b['h'] or 0), 27)
    if n.startswith('ヴィーナス'): h = 19
    B.append(dict(b, h=h))
kot = lambda x0, z0, x1, z1: Polygon([(x0 / K, -z0 / K), (x1 / K, -z0 / K), (x1 / K, -z1 / K), (x0 / K, -z1 / K)])
B += [dict(g=kot(*r), n=n, h=h, fl=None) for *r, n, h in ((-184, -104, -40, -62, 'tvkaki', 17), (-184, -101, -136, -65, 'tvbarat', 86), (-88, -101, -40, -65, 'tvtimur', 86))]
pickle.dump(dict(building=B, segment=seg), open(sys.argv[2], 'wb')); print(len(B), 'gedung', len(seg), 'ruas', sorted({(b['n'] or '-')[:8] for b in B if b['h'] and b['h'] > 40}))
