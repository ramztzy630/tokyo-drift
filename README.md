# Tokyo drift (Three.js)

Purwarupa dari `PLAN.md`: Shibuya dan Ginza dari data peta asli, arena teluk untuk latihan, waktu senja atau malam, dan empat mobil hasil modeling Blender (911 GT3 RS, SF90 Stradale, Senna, Zonda R).

- `npm start` menjalankan game di komputer, `npm test` menjalankan tes fisika.
- `js/physics.js` simulasi mobil (480 langkah/detik), tidak bergantung pada three.js.
- `js/cars.js` data mobil dan setelan Grip/Drift.
- `js/world.js` arena, `js/carmesh.js` pemuat mobil + jam cockpit, `js/controls.js` sentuh/keyboard/gamepad, `js/fx.js` asap/jejak/api knalpot/suara, `js/hud.js` speedometer dan setir sentuh (SVG), `js/jam/` jam cockpit tiap mobil.
- `js/kota.js` kota (cahaya senja/malam, relief fasad, langit, warna akhir, pantulan, pemilihan bagian yang tampak), `js/medan.js` batas jalan dan tinggi trotoar.
- `blender/kota/` kota: `fasad.py` modul gedung dan toko, `properti.py` tiang/lampu/kendaraan, `bangun.py` merakit satu zona jadi `model/<zona>.bin` + dua gambar: `-cahaya` (lampu malam) dan `-senja` (tinggi bayangan matahari, tanah yang kena sinar, langit terlihat).
- `peta/` pengambil data jalan dan gedung. `alat/` pembuat papan iklan, pengemas tekstur, dan suara mesin.
- Foto acuan mobil (`ref/`) tidak ikut di repo.
- `blender/` model mobil: `bodi.py` permukaan, `potong.py` panel, `mobil/<id>*.py` bentuk tiap mobil (aturannya di `mobil/__init__.py`), `ekspor.py` penyederhanaan + AO. `blender/buat.sh <id>` membangun ulang `model/<id>.glb` (perlu `pip install bpy`, `npm install`).
- `alat/suara.py <id>` membuat suara mesin tiap mobil (`model/suara-<id>.bin`), diperiksa `alat/uji_suara.py`.
- `test/lihat.cjs`, `test/dekat.cjs`, `test/kota.cjs`, `test/foto_kota.cjs`, dan `test/mobil_foto.cjs` memotret game untuk diperiksa; `test/ganti.cjs` menguji ganti mobil/peta.

## Patokan handling
Setelan Grip, aspal kering, semua dalam toleransi 10%: 0-100 km/j, 400 m, top speed, rem 70-0 mph, skidpad, downforce.
Rasio gigi memakai data 911 GT3 (992) PDK; final drive 4.54, inersia, pegas, dan titik berat adalah perkiraan yang dituning supaya cocok. Mobil lain memakai angka pabrik/uji sebagai acuan dengan cara yang sama.

## Membangun ulang kota
Perlu `pip install bpy shapely scipy pillow` dan folder font (`FONTDIR`).
1. `peta/unduh_overture.py`, lalu `peta/petik_shibuya.py` atau `alat/ambil_zona.py` untuk zona lain
2. `alat/papan.py <font> <fasad>`; `blender/kota/fasad.py <fasad> u 0,1,...` dan `s 0,1,...`; `alat/kemas_tekstur.py <fasad>`
3. `blender/kota/properti.py model/properti.bin`, `blender/kota/bangun.py <shibuya|ginza> <peta.pkl> <papan.json> model/<zona>.bin`

## Belum ada
Suhu ban, kontrol tilt, dua mobil lain, tol C1, Odaiba, Daikoku. FPS kota di HP target belum diukur.

## Sumber
Data peta: (c) OpenStreetMap contributors, Overture Maps Foundation. three.js: lisensi MIT. Semua merek di papan iklan dan toko fiktif.
