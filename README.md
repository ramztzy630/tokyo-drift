# Tokyo drift (Three.js)

Purwarupa Fase 0 dan 1 dari `PLAN.md`: tes FPS untuk HP dan arena uji handling dengan mobil sementara.

- `npm start` menjalankan game di komputer, `npm test` menjalankan tes fisika.
- `js/physics.js` simulasi mobil (480 langkah/detik), tidak bergantung pada three.js.
- `js/cars.js` data mobil dan setelan Grip/Drift.
- `js/world.js` arena, `js/carmesh.js` mobil sementara + cockpit, `js/controls.js` sentuh/keyboard/gamepad, `js/fx.js` asap/jejak/suara, `js/bench.js` tes FPS.
- `ref/` foto acuan GT3 RS untuk modeling Fase 2.

## Patokan handling
Setelan Grip, aspal kering, semua dalam toleransi 10%: 0-100 km/j, 400 m, top speed, rem 70-0 mph, skidpad, downforce.
Rasio gigi memakai data 911 GT3 (992) PDK; final drive 4.54, inersia, pegas, dan titik berat adalah perkiraan yang dituning supaya cocok.

## Belum ada
Suhu ban, spion, kontrol tilt, AWD/hybrid, model mobil Blender.
Data peta nanti: (c) OpenStreetMap contributors, Overture Maps Foundation. three.js: lisensi MIT.
