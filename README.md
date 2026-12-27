# Tokyo drift (Three.js)

Purwarupa dari `PLAN.md`: Shibuya, Ginza, dan Odaiba dari data peta asli, disambung jalan tol, terowongan, dan jembatan jadi satu dunia bebas jelajah bersama arena teluk. Ada lalu lintas mobil biasa, waktu senja atau malam, dan enam mobil hasil modeling Blender (911 GT3 RS, SF90 Stradale, Senna, Zonda R, 911 Turbo S, P1).

- `npm start` menjalankan game di komputer, `npm test` menjalankan tes fisika, lajur, dan lalu lintas; `npm run test:web` menguji dunia dan menu di browser (perlu Playwright).
- `js/physics.js` simulasi mobil (480 langkah/detik), tidak bergantung pada three.js.
- `js/cars.js` data mobil dan setelan Grip/Drift.
- `js/dunia.js` menyatukan zona, tol (`js/tol.js`), arena (`js/world.js`), dan lajur; `js/lalin.js` + `js/arus.js` lalu lintas; `js/petamini.js` minimap.
- `js/aset.js` pemuat KTX2/Draco/HDRI. `js/lapis.js` gambar akhir: tingkat resolusi, bloom kecil, ACES.
- Dunia dimuat sekali di awal dan semua shader disiapkan di layar muat, jadi tidak ada yang dibuat saat mobil melaju. `vendor/basis/basis_transcoder.js` diubah sedikit supaya jalan tanpa `unsafe-eval`.
- `js/carmesh.js` pemuat mobil + jam cockpit, `js/controls.js` sentuh/keyboard/gamepad, `js/fx.js` asap/jejak/api knalpot/suara, `js/hud.js` speedometer dan setir sentuh (SVG), `js/jam/` jam cockpit tiap mobil.
- `js/kota.js` kota (cahaya senja/malam, relief fasad, langit, warna akhir, pantulan, pemilihan bagian yang tampak), `js/medan.js` batas jalan dan tinggi trotoar.
- `blender/kota/` kota: `fasad.py` modul gedung dan toko, `properti.py` tiang/lampu/kendaraan, `bangun.py` merakit satu zona jadi `model/<zona>.bin` + dua gambar: `-cahaya` (lampu malam) dan `-senja` (tinggi bayangan matahari, tanah yang kena sinar, langit terlihat).
- `peta/` pengambil data jalan dan gedung. `alat/` pembuat papan iklan, pengemas tekstur, dan suara mesin.
- `js/ringan.js` versi menengah mobil pemain untuk kamera kejar (dihitung saat memuat dengan meshoptimizer, MIT). `js/catat.js` catatan FPS selama menyetir. `test/irama.cjs` menguji mode Stabil 60 dan resolusi otomatis dengan layar dan GPU tiruan; `test/tahan.cjs` mencari kerja/memori yang menumpuk selama 12 menit menyetir.
- Foto acuan mobil (`ref/`) tidak ikut di repo.
- `blender/` model mobil: `bodi.py` permukaan, `potong.py` panel, `mobil/<id>*.py` bentuk tiap mobil (aturannya di `mobil/__init__.py`), `ekspor.py` penyederhanaan + AO. `blender/buat.sh <id>` membangun ulang `model/<id>.glb` (perlu `pip install bpy`, `npm install`).
- `alat/suara.py <id>` membuat suara mesin tiap mobil (`model/suara-<id>.bin`), diperiksa `alat/uji_suara.py`.
- `test/lihat.cjs`, `test/foto.cjs`, dan `test/mobil_foto.cjs` memotret game untuk diperiksa; `test/ganti.cjs` menekan semua tombol menu; `test/keliling.cjs` menyetir otomatis ke semua zona; `test/laju.cjs` mengukur beban saat melaju 0-198 km/jam.

## Patokan handling
Setelan Grip, aspal kering, semua dalam toleransi 10%: 0-100 km/j, 400 m, top speed, rem 70-0 mph, skidpad, downforce.
Rasio gigi memakai data 911 GT3 (992) PDK; final drive 4.54, inersia, pegas, dan titik berat adalah perkiraan yang dituning supaya cocok. Mobil lain memakai angka pabrik/uji sebagai acuan dengan cara yang sama.

## Membangun ulang kota
Perlu `pip install bpy shapely scipy pillow` dan folder font (`FONTDIR`).
1. `peta/unduh_overture.py`, lalu `peta/petik_shibuya.py` atau `alat/ambil_zona.py` untuk zona lain
2. `alat/papan.py <font> <fasad>`; `blender/kota/fasad.py <fasad> u 0,1,...` dan `s 0,1,...`; `node alat/kemas_ktx2.mjs <fasad>` dan `... papan <png>`
3. `blender/kota/properti.py model/properti.bin`, `blender/kota/bangun.py <shibuya|ginza> <peta.pkl> <papan.json> model/<zona>.bin`
4. `python blender/kota/tol.py` untuk tol, laut, dan `model/dunia.json`; `node alat/kemas_ktx2.mjs zona <zona>` untuk peta cahaya (`-cahaya.webp` dan `-senja.webp` hanya bahan, tidak dimuat game)
5. `node alat/kemas_glb.mjs` mengemas mobil dengan Draco

## Belum ada
Kontrol tilt, balap lawan AI, time attack, Daikoku PA. FPS dunia gabungan di HP target belum diukur.

## Sumber
Data peta: (c) OpenStreetMap contributors, Overture Maps Foundation. three.js: lisensi MIT. Model mobil lalu lintas: CC-BY 4.0, rincian di `model/LISENSI-NPC.md`. Langit HDRI: Poly Haven (CC0). Semua merek di papan iklan dan toko fiktif.
