# Tokyo drift (Three.js)

Purwarupa Fase 0 sampai 3 dari `PLAN.md`: Shibuya malam hari dari data peta asli, arena teluk untuk latihan, dan 911 GT3 RS hasil modeling Blender.

- `npm start` menjalankan game di komputer, `npm test` menjalankan tes fisika.
- `js/physics.js` simulasi mobil (480 langkah/detik), tidak bergantung pada three.js.
- `js/cars.js` data mobil dan setelan Grip/Drift.
- `js/world.js` arena, `js/carmesh.js` pemuat mobil + jam cockpit, `js/controls.js` sentuh/keyboard/gamepad, `js/fx.js` asap/jejak/suara, `js/bench.js` tes FPS.
- `js/kota.js` Shibuya (gambar, pantulan, pemilihan bagian yang tampak), `js/medan.js` batas jalan dan tinggi trotoar.
- `blender/kota/` kota: `fasad.py` modul gedung dan toko, `properti.py` tiang/lampu/kendaraan, `bangun.py` merakit kota jadi `model/shibuya.bin`.
- `peta/` pengambil data jalan dan gedung. `alat/` pembuat papan iklan, pengemas tekstur, dan suara mesin.
- Foto acuan mobil (`ref/`) tidak ikut di repo.
- `blender/` model mobil: `bodi.py` permukaan, `potong.py` panel, `gt3rs.py` komponen luar dan roda, `kabin.py` interior, `ekspor.py` penyederhanaan + AO. `blender/buat.sh` membangun ulang `model/gt3rs.glb` (perlu `pip install bpy`, `npm install`).
- `test/lihat.cjs` dan `test/dekat.cjs` memotret game untuk diperiksa.

## Patokan handling
Setelan Grip, aspal kering, semua dalam toleransi 10%: 0-100 km/j, 400 m, top speed, rem 70-0 mph, skidpad, downforce.
Rasio gigi memakai data 911 GT3 (992) PDK; final drive 4.54, inersia, pegas, dan titik berat adalah perkiraan yang dituning supaya cocok.

## Membangun ulang kota
Perlu `pip install bpy shapely scipy pillow` dan folder font (`FONTDIR`).
1. `peta/unduh_overture.py`, lalu `peta/petik_shibuya.py`
2. `alat/papan.py <font> <fasad>`; `blender/kota/fasad.py <fasad> u 0,1,...` dan `s 0,1,...`; `alat/kemas_tekstur.py <fasad>`
3. `blender/kota/properti.py model/properti.bin`, `blender/kota/bangun.py <peta.pkl> <papan.json> model/shibuya.bin`

## Belum ada
Suhu ban, kontrol tilt, AWD/hybrid, lima mobil lain, zona Tokyo lain. FPS Shibuya di HP target belum diukur.

## Sumber
Data peta: (c) OpenStreetMap contributors, Overture Maps Foundation. three.js: lisensi MIT. Semua merek di papan iklan dan toko fiktif.
