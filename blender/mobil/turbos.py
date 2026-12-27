"""911 Turbo S (992): lihat blender/mobil/__init__.py untuk kontrak modul mobil."""
from mobil.turbos_luar import rakit_mobil, roda, kaliper, XF, XR
from mobil.turbos_kabin import rakit_kabin, setir
from mobil.turbos_tekstur import gambar
SETIR = (.36, .808, .185, .36)
RODA = dict(depan=(XF, .343, 1.225), belakang=(XR, .361, -1.225))
MATA = (.36, 1.085, -.42)
WARNA = dict(cahaya=(1, 1, 1), velg=(.030, .031, .033), perak=(.50, .50, .51), kaliper=(.012, .012, .013), lis=(.16, .16, .165), jahit=(.34, .30, .25), krem=(.150, .128, .104), piano=(.007, .007, .008), sabuk=(.03, .03, .032), abu=(.026, .027, .029))
GRUP = dict(cahaya='cahaya', lis='kilap', perak='kilap', krem='kulit', piano='piano')
BAHAN = {'cahaya': dict(col=(.55, .60, .66), rough=.4), 'cat': dict(col=(.36, .335, .285), metal=0, rough=.25, coat=1), 'perak': dict(col=(.6, .6, .61), metal=1, rough=.25), 'krem': dict(col=(.15, .128, .104), rough=.5), 'piano': dict(col=(.007, .007, .008), rough=.08, coat=1), 'velg': dict(col=(.03, .031, .033), metal=.5, rough=.35), 'kaliper': dict(col=(.012, .012, .013), rough=.25), 'lis': dict(col=(.2, .2, .205), metal=1, rough=.35)}
