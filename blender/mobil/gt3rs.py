"""911 GT3 RS (992): lihat blender/mobil/__init__.py untuk kontrak modul mobil."""
from mobil.gt3rs_luar import rakit_mobil, roda, kaliper
from mobil.gt3rs_kabin import rakit_kabin, setir
import tekstur
SETIR = (.36, .808, .185, .36)            # x, y, z pusat setir, kemiringan (rad)
RODA = dict(depan=(.815, .350, 1.2285), belakang=(.791, .367, -1.2285))
MATA = (.36, 1.085, -.42)
WARNA, GRUP, BAHAN = {}, {}, {'cat': dict(col=(.215, .305, .405), metal=.25, rough=.30, coat=1)}
gambar = tekstur.gambar_gt3rs
