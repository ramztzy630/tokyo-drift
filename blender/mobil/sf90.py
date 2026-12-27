"""Ferrari SF90 Stradale. Kontrak modul: blender/mobil/__init__.py"""
from mobil.sf90_luar import rakit_mobil, roda, kaliper
from mobil.sf90_kabin import rakit_kabin, setir
from mobil.sf90_gambar import gambar
SETIR = (.37, .728, .30, .36)
RODA = dict(depan=(.8395, .343, 1.325), belakang=(.826, .349, -1.325))
MATA = (.37, .990, -.30)
WARNA = dict(jahit=(.50, .010, .010), garis=(.62, .012, .010), celah=(.0035, .0035, .004), kawat=(.020, .020, .021), tutupmesin=(.42, .010, .008), kacamata=(.35, .38, .42), velg=(.014, .014, .015), cakram=(.085, .083, .080), sabuk=(.012, .012, .013), kuning=(.80, .52, .01), kaliper=(.012, .012, .012), logam=(.42, .42, .43), led1=(.02, .55, .06), led2=(.80, .42, .01), led3=(.85, .02, .01))
GRUP = dict(garis='polos', celah='polos', kawat='polos', tutupmesin='polos', kacamata='kilap', logam='kilap', piano='piano', led1='polos', led2='polos', led3='polos')
BAHAN = {'cat': dict(col=(.018, .0185, .020), metal=.30, rough=.42, coat=.15), 'piano': dict(col=(.005, .005, .006), rough=.06, coat=1), 'velg': dict(col=(.014, .014, .015), metal=.6, rough=.35), 'logam': dict(col=(.42, .42, .43), metal=1, rough=.3), 'cakram': dict(col=(.085, .083, .08), metal=.3, rough=.45), 'kacamata': dict(col=(.35, .38, .42), metal=.8, rough=.1)}
