# Plan: game drift Tokyo (Three.js + Blender headless)

Target: jalan di browser Infinix Hot 60 Pro+, handling simulasi, ada cockpit view, 6 mobil dari foto kamu, map Tokyo dari data OpenStreetMap yang dipadatkan. Setelah Tokyo bagus, baru meluas ke seluruh Jepang.

## 1. Keputusan utama

| Hal | Pilihan | Alasan |
|---|---|---|
| Suasana | **Malam, aspal basah, neon** | Paling "Tokyo", dan paling ringan: cahaya bisa di-bake, jarak pandang bisa dipendekkan |
| Render | Three.js, WebGL2 | Pilihan aman untuk GPU Mali kelas ini |
| Fisika mobil | Buatan sendiri, 120 langkah/detik | Physics engine umum tidak punya model ban untuk drift |
| Modeling | Blender headless (`bpy`), semua lewat script | Bisa diulang dan diperbaiki tanpa mulai dari nol |
| Data map | Overture Maps, sumber jalannya OpenStreetMap | Data Tokyo sudah berhasil saya baca |
| Mobil pertama | **Porsche 911 GT3 RS** | Foto paling jelas, penggerak belakang, dan bodi dasarnya dipakai lagi untuk 911 Turbo S |
| Urutan kerja | Satu mobil + satu zona sampai bagus, baru diperbanyak | Kesalahan ketahuan saat masih murah diperbaiki |

## 2. Batas HP target

Helio G200, GPU Mali-G57 MC2, RAM 8 GB, layar 2720 x 1224. Skor 3DMark Wild Life sekitar 1.360 (sekitar 8 FPS), jadi **GPU-nya lemah**. Grafis setara game konsol tidak realistis. Yang realistis: tampilan bagus karena cahaya, pantulan, dan detail sudah "dimasak" di Blender.

Angka di bawah adalah anggaran awal, lalu dikoreksi dengan tes di HP kamu (Fase 0):

| Item per frame | Batas |
|---|---|
| Target FPS | 60, dengan mode hemat 30 stabil |
| Resolusi render 3D | sekitar 50% (1360 x 612), naik-turun otomatis; HUD tetap tajam |
| Draw call | maks. 120 |
| Segitiga | maks. 250 ribu |
| Memori tekstur GPU | maks. 250 MB |
| Download awal | maks. 30 MB, zona lain dimuat sambil jalan |

Cara supaya tetap bagus:
- **Cahaya bake:** lampu jalan, neon, dan bayangan gedung disimpan di tekstur. Hanya mobil yang punya bayangan real-time.
- **Detail lewat normal map:** panel gap, baut, dan ventilasi dibuat di model high-poly, lalu dipindah ke model ringan.
- **Tekstur KTX2 (ASTC di HP):** jauh lebih hemat memori daripada PNG/JPG.
- **Aspal basah palsu:** pantulan dari cubemap dan tekstur neon terbalik, bukan ray tracing.
- **LOD, instancing, gabung mesh:** gedung jauh jadi kotak bertekstur; tiang, pohon, dan pagar digambar sekali jalan.
- **Bloom kecil saja:** pendar lampu dihitung di gambar beresolusi rendah dan bisa dimatikan di pengaturan.

## 3. Mobil

Identifikasi dari foto. Angka tenaga dan bobot dari pengetahuan umum dan dicek ulang saat tuning.

| Mobil | Ciri di foto | Penggerak | Tenaga / bobot kira-kira | Karakter |
|---|---|---|---|---|
| Porsche 911 GT3 RS (992) | Abu-abu, garis karbon, velg biru | RWD | 525 PS / 1.450 kg | Presisi, mesin belakang, enak untuk belajar |
| Porsche 911 Turbo S (992) | Krem abu, atap hitam | AWD | 650 PS / 1.640 kg | Stabil, akselerasi kuat |
| McLaren P1 | Oranye, karbon hitam | RWD hybrid | 916 PS / 1.450 kg | Buas, ban gampang lepas |
| McLaren Senna | Hijau mint, aksen oranye | RWD | 800 PS / 1.300 kg | Downforce besar |
| Ferrari SF90 Stradale | Hitam doff, garis merah | AWD hybrid | 1.000 PS / 1.600 kg | Paling cepat di jalan lurus |
| Pagani Zonda R | Full karbon | RWD | 750 PS / 1.100 kg | Mobil balap, ringan dan liar |

Mobil AWD diberi **setup drift** yang mengalirkan tenaga ke belakang supaya tetap bisa sliding.

**Anggaran per mobil**
- Eksterior pemain: 40-50 ribu segitiga, lalu versi 12 ribu dan 3 ribu untuk jarak jauh.
- Interior: 35-45 ribu segitiga, hanya dimuat penuh saat cockpit view.
- Maksimal 12 draw call per mobil.

**Proses modeling**
1. Cocokkan kamera Blender dengan sudut foto.
2. Bangun bodi dari kurva dan permukaan halus sesuai ukuran asli.
3. Render dari sudut yang sama, tumpuk dengan foto, perbaiki sampai siluetnya pas.
4. Buat detail high-poly, bake ke versi ringan, ekspor GLB.
5. Kirim gambar perbandingan ke kamu untuk disetujui.

**Risiko terbesar proyek ini ada di sini.** Tiap mobil hanya punya satu foto dari depan samping. Bagian belakang, sisi lain, dan interior tidak kelihatan, jadi perlu referensi tambahan. Tanpa itu, bagian tersebut hanya perkiraan.

## 4. Handling

- **Ban:** model Pacejka dengan grip samping dan dorong yang saling berebut. Ini yang membuat gas berlebih melepas ban belakang.
- **Perpindahan bobot:** rem membebani depan, gas membebani belakang, suspensi dan anti-roll bar per roda.
- **Drivetrain:** kurva torsi, gigi, kopling, LSD, engine brake, turbo lag, tenaga hybrid.
- **Lain-lain:** downforce, suhu ban, aspal basah lebih licin.
- **Teknik drift yang harus bisa:** handbrake, clutch kick, power over, lift-off, feint, dan transisi kiri-kanan.

**Bantuan untuk layar sentuh:** ABS, traksi, stabilitas, dan countersteer assist, masing-masing bisa dimatikan. Fisikanya tetap sama; bantuan hanya menghaluskan input jempol.

**Bukti "mirip dunia nyata":** tes otomatis 0-100 km/jam, jarak rem 100-0, dan G menikung dibandingkan data mobil asli, target selisih maks. 10%.

## 5. Kamera dan kontrol

- **Cockpit:** posisi mata pengemudi, setir dan jarum speedometer bergerak, kepala ikut G-force, pandangan mengarah ke arah drift, spion tengah resolusi rendah yang bisa dimatikan.
- **Lainnya:** kejar dekat, kejar jauh, kap mesin, dan replay sinematik.
- **Kontrol:** setir sentuh atau tilt, pedal gas/rem analog, handbrake, kopling, dan gamepad Bluetooth.

## 6. Map Tokyo

![Peta zona](peta-zona.png)

| Zona | Isi | Fungsi | Gedung di data |
|---|---|---|---|
| 1. Shibuya | Scramble Crossing, Dogenzaka, gang sempit | Drift teknis | 6.384 |
| 2. C1 + Ginza + Tokyo Tower | Loop tol Shuto, terowongan, jalan mewah | Balap malam | 24.172 |
| 3. Rainbow Bridge + Odaiba | Jembatan, pelabuhan, lahan kosong | Top speed dan arena drift | 1.427 |
| 4. Daikoku PA | Ramp spiral dan parkiran meet | Tempat kumpul, drift spiral | 191 |

Daikoku sebenarnya di Yokohama, tapi terhubung lewat tol Wangan dan ikonik untuk budaya mobil Jepang.

**Cara memadatkan**
- Persimpangan dan landmark dipertahankan skala asli.
- Ruas lurus yang membosankan dipotong. Loop C1 asli sekitar 15 km menjadi sekitar 5 km.
- Jalan dilebarkan sekitar 25%, tikungan tertentu dibuka supaya bisa di-drift.
- Total awal sekitar 12 km jalan, satu dunia tersambung tanpa loading antar zona.

**Yang perlu diakali**
- Hanya 27% gedung Shibuya dan 11% gedung zona C1 punya data tinggi atau jumlah lantai. Sisanya diperkirakan dari luas dan tipe gedung; landmark dibuat manual.
- Gedung memakai kit modular (ruko, apartemen, kantor, konbini) dengan atlas tekstur bersama.
- Tekstur aspal, beton, keramik, dan neon dibuat prosedural di Blender lalu di-bake.
- Merek papan iklan dibuat fiktif.

**Meluas ke Jepang:** map disimpan sebagai petak 256 m yang dimuat dan dibuang otomatis. Menambah kota berarti menjalankan pipeline yang sama dengan koordinat baru. Urutan usulan: touge Hakone, Yokohama, Osaka, Kyoto, lalu daerah lain.

## 7. Isi game versi awal

- Free roam, time attack, drift score, dan balap lawan 3 mobil AI.
- Skor drift dari sudut, kecepatan, durasi, dan jarak ke tembok.
- Lalu lintas ringan, lajur kiri seperti Jepang.
- Garasi: ganti warna dan setup Grip/Drift.
- Suara mesin per mobil, ban, angin, dan gema terowongan.

Belum termasuk: multiplayer online, kerusakan mobil, dan modifikasi bodi.

## 8. Fase dan syarat lulus

| Fase | Dikerjakan | Lulus kalau |
|---|---|---|
| **0. Tes HP** | Scene uji dengan beban sesuai anggaran di bagian 2 | Kamu buka di Infinix dan FPS-nya terukur |
| **1. Handling** | Mobil kotak di arena polos, semua teknik drift, cockpit cam dasar | Tes angka lolos **dan** kamu bilang enak disetir |
| **2. GT3 RS** | Eksterior, interior, material, LOD | Cocok dengan foto dan tetap 60 FPS |
| **3. Shibuya** | Pipeline map, kit gedung, neon, aspal basah | Terasa Shibuya, 60 FPS (mode hemat 30) |
| **4. Gameplay** | Skor, time attack, AI, suara, menu | Satu zona enak dimainkan dari awal sampai akhir |
| **5. Tokyo lengkap** | 5 mobil lain, zona 2-4, streaming | Keliling semua zona 15 menit tanpa crash atau FPS turun drastis |
| **6. Jepang** | Kota berikutnya | Sesuai syarat lulus Tokyo |

Kalau satu fase belum lulus, tidak lanjut ke fase berikutnya.

## 9. Yang sudah saya uji

| Uji | Hasil |
|---|---|
| Blender 5.3.1 headless, ekspor GLB | Berhasil |
| Bake cahaya di CPU | Berhasil, 44 detik untuk scene uji 1024 px / 64 sampel. Layak, tapi map harus di-bake per petak |
| Data jalan dan gedung Tokyo | Berhasil untuk keempat zona |
| FPS di Infinix | Arena sekitar 80-90 FPS (fase awal). Dunia gabungan **belum** diukur |
| Beban saat melaju 0-198 km/jam | 100-113 draw call, 209-242 ribu segitiga dengan lalu lintas, tidak ada tekstur atau shader baru |
| Download awal | Sekitar 29 MB, seluruh dunia sekaligus |

## 10. Risiko

| Risiko | Penanganan |
|---|---|
| Model mobil kurang mirip | Referensi tambahan dan persetujuan per mobil |
| HP panas lalu FPS turun | Tes 15 menit, resolusi otomatis, mode 30 FPS |
| Merek mobil dan judul "Tokyo Drift" milik pihak lain | Sebelum dirilis publik atau dijual, ganti nama, logo, dan judul atau urus lisensi |
| Lisensi data map (ODbL) | Tampilkan "© OpenStreetMap contributors, Overture Maps Foundation" di game |

## 11. Yang dibutuhkan dari kamu

1. **Foto tambahan GT3 RS:** depan, samping, belakang, atas, dan interior dari kursi pengemudi. Mobil lain menyusul.
2. **Repo GitHub** untuk menyimpan proyek, karena ruang kerja ini sementara.
3. **Tes di HP** tiap akhir fase, terutama rasa handling.
