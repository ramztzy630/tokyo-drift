# Tokyo drift (Three.js)

Purwarupa Fase 0 sampai 2 dari `PLAN.md`: tes FPS untuk HP, arena uji handling, dan 911 GT3 RS hasil modeling Blender.

- `npm start` menjalankan game di komputer, `npm test` menjalankan tes fisika.
- `js/physics.js` simulasi mobil (480 langkah/detik), tidak bergantung pada three.js.
- `js/cars.js` data mobil dan setelan Grip/Drift.
- `js/world.js` arena, `js/carmesh.js` pemuat mobil + jam cockpit, `js/controls.js` sentuh/keyboard/gamepad, `js/fx.js` asap/jejak/suara, `js/bench.js` tes FPS.
- Foto acuan mobil (`ref/`) tidak ikut di repo.
- `blender/` model mobil: `bodi.py` permukaan, `potong.py` panel, `gt3rs.py` komponen luar dan roda, `kabin.py` interior, `ekspor.py` penyederhanaan + AO. `blender/buat.sh` membangun ulang `model/gt3rs.glb` (perlu `pip install bpy`, `npm install`).
- `test/lihat.cjs` dan `test/dekat.cjs` memotret game untuk diperiksa.

## Patokan handling
Setelan Grip, aspal kering, semua dalam toleransi 10%: 0-100 km/j, 400 m, top speed, rem 70-0 mph, skidpad, downforce.
Rasio gigi memakai data 911 GT3 (992) PDK; final drive 4.54, inersia, pegas, dan titik berat adalah perkiraan yang dituning supaya cocok.

## Belum ada
Suhu ban, spion yang memantulkan, kontrol tilt, AWD/hybrid, lima mobil lain, peta Tokyo asli.
Data peta nanti: (c) OpenStreetMap contributors, Overture Maps Foundation. three.js: lisensi MIT.
