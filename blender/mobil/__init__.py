"""Satu berkas per mobil. Kontrak (sumbu: x samping kiri+, y atas, z depan; z=0 tengah wheelbase; tanah y=0; meter):
rakit_mobil(h) -> (B, K)   B: dict bahan -> [(v,f,n) atau (v,f,n,uv)]; panggil bodi.pakai(medan, kotak) dulu. K boleh None.
rakit_kabin() -> dict, setir() -> dict (pusat setir di 0,0,0, bidang setir xy menghadap -z, belum dimiringkan)
roda(depan) -> dict (pusat 0,0,0, sisi luar +x), kaliper(depan) -> (v,f,n)
SETIR=(x,y,z,miring) RODA=dict(depan=(x,r,z), belakang=(x,r,z)) MATA=(x,y,z) mata pengemudi
WARNA: tambahan/ganti warna bahan (linear). GRUP: bahan -> grup material game. BAHAN: tampilan pratinjau Blender (col, metal, rough, coat).
gambar(D): menggambar D/stiker.png (RGBA 2048x1024), D/layar.png (1024x1024), D/gauge.png (768x288, contoh jam).
"""
import importlib
def muat(id): return importlib.import_module('mobil.' + id)
