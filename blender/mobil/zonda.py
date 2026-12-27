"""Pagani Zonda R: lihat blender/mobil/__init__.py untuk kontrak modul mobil."""
from mobil.zonda_luar import rakit_mobil, roda, kaliper
from mobil.zonda_kabin import rakit_kabin, setir, SETIR, MATA
from mobil.zonda_tekstur import gambar
RODA = dict(depan=(.850, .345, 1.3925), belakang=(.825, .355, -1.3925))
WARNA = dict(sabuk=(.045, .047, .052), jahit=(.10, .10, .105), kuning=(.62, .40, .02), velg=(.016, .016, .018), merah3=(.55, .010, .012), oranye=(.85, .24, .02), cakram=(.105, .105, .11), abu=(.030, .031, .034))
GRUP = {'merah3': 'polos'}
BAHAN = dict(velg=dict(col=(.016, .016, .018), metal=.6, rough=.34, coat=.4), merah3=dict(col=(.55, .010, .012), rough=.25, coat=1), cakram=dict(col=(.105, .105, .11), metal=.6, rough=.45), cat=dict(col=(.02, .02, .022), rough=.2, coat=1))
