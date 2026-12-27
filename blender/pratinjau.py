import sys, time, numpy as np; sys.path.insert(0, '.'); import studio, gt3rs, bagian, tekstur, kabin; t = time.time(); O = sys.argv[1]; views = sys.argv[2].split(',')

B, K = gt3rs.rakit_mobil(float(sys.argv[3]) if len(sys.argv) > 3 else .014); print('rakit', round(time.time() - t, 1))
s = studio.fresh(); studio.studio(s); M = studio.mat
mats = dict(cat=M('cat', (.215, .305, .405), .25, .30, 1), abu=M('abu', (.028, .03, .033), .4, .35), alkantara=M('alkantara', (.045, .046, .050), 0, .95), kulit=M('kulit', (.025, .025, .027), 0, .5), jahit=M('jahit', (.02, .07, .45), 0, .6), kuning=M('kuning', (.75, .55, .01), 0, .6), sabuk=M('sabuk', (.02, .06, .28), 0, .8), kaca=M('kaca', (.02, .03, .03), .0, .03, 1, .32), hitam=M('hitam', (.012, .012, .013), 0, .45), gelap=M('gelap', (.004, .004, .004), 0, .6), karbon=M('karbon', (.022, .023, .025), .3, .32, .7), krom=M('krom', (.6, .6, .62), 1, .18), merah=M('merah', (.5, .01, .01), 0, .3, 0, 1, (1, .03, .02), 6), merah2=M('merah2', (.25, .006, .006), 0, .15, 1), oranye=M('oranye', (.8, .22, .01), 0, .2, 1), drl=M('drl', (.8, .82, .85), 0, .15, 1, 1, (1, 1, 1), .4), mika=M('mika', (.02, .022, .025), 0, .03, 1, .28), ban=M('ban', (.012, .012, .012), 0, .75), velg=M('velg', (.018, .045, .20), .75, .28, .6), cakram=M('cakram', (.16, .16, .16), .7, .4), kaliper=M('kaliper', (.01, .01, .01), .2, .3, 1))
mats.update(tekstur.bahan())
def put(k, m): tekstur.uv(studio.obj(k, m[0], m[1], mats[k], m[2]), k, m)
T = 0
for k, L in kabin.rakit_kabin().items(): B[k] += L
for k, L in B.items(): m = bagian.rakit(*L); T += len(m[1]); put(k, m)
for dp, z, y, tx in ((1, 1.2285, .35, .815), (0, -1.2285, .367, .791)):
    W = gt3rs.roda(dp); W['kaliper'] = [gt3rs.kaliper(dp)]
    for k, L in W.items(): m = bagian.pindah(bagian.rakit(*L), (tx, y, z)); T += 2 * len(m[1]); put(k, m); put(k, bagian.cermin(m))
S_ = kabin.setir()
for k, L in S_.items(): m = bagian.pindah(bagian.rakit(*L), (kabin.X, .808, .185), .36); T += len(m[1]); put(k, m)
print('segitiga', T, round(time.time() - t, 1), flush=True); C = dict(a34=((-3.7, -5.6, 1.5), (0, -.15, .55), 62, (960, 504)), b34=((-4.0, 5.4, 1.7), (0, .15, .6), 62, (960, 504)), side=((-12, 0, .75), (0, 0, .66), 88, (1200, 440)), front=((0, -9, 1.0), (0, 0, .66), 125, (1000, 620)), rear=((0, 9, 1.0), (0, 0, .66), 125, (1000, 620)), foto=((-3.1, -4.4, 2.2), (.05, 0, .5), 50, (1000, 760)), kokpit=((.36, .42, 1.085), (.30, -1.0, .88), 21, (1100, 620)), hl=((-1.6, -3.9, 1.1), (-.35, -1.7, .55), 80, (1000, 640)))
for n in views: l, tt, L, r = C[n]; studio.shot(s, f'{O}/{n}.png', l, tt, L, r, 14)
print('total', round(time.time() - t, 1))
