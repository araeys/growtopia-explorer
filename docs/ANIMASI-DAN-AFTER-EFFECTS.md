# Cara animate karakter Growtopia + convert ke After Effects

Dibuat oleh **Raey ([@araeys](https://github.com/araeys))**. Panduan ini nyeritain cara film pendek pixel art dibikin dari kode (Python), terus filmnya diubah jadi project After Effects 2026 yang bisa diedit beneran: badan per part, kamera 3D, lampu, partikel. Bukan mp4 yang ditempel.

Skripnya ada di [`scripts/animasi`](../scripts/animasi). Contohnya selalu film yang sama: **HOLD ON**, 99,7 detik, 1920x1080, 60 fps, 33 shot.

```mermaid
graph LR
    A[Item & block Growtopia] --> B[Rig karakter]
    A --> C[Set 2.5D]
    V[Voice over + waktu tiap kata] --> D[Shot]
    B --> D
    C --> D
    D --> E[Render mp4]
    D --> F[Rekam posisi semua benda]
    F --> G[Keyframe + PNG]
    G --> H[Project .aep]
```

**Isi**

1. [Rig karakter](#1-rig-karakter)
2. [Gerak](#2-gerak)
3. [Akting: mata, mulut, badan](#3-akting-mata-mulut-badan)
4. [Kamera](#4-kamera)
5. [Set gua: 2.5D dari block asli](#5-set-gua-25d-dari-block-asli)
6. [Cahaya, partikel, musuh](#6-cahaya-partikel-musuh)
7. [Suara](#7-suara)
8. [Render dan ngecek](#8-render-dan-ngecek)
9. [Convert ke After Effects](#9-convert-ke-after-effects)
10. [Jebakan After Effects](#10-jebakan-after-effects)
11. [Checklist sebelum film dikasih liat](#11-checklist-sebelum-film-dikasih-liat)

---

## 1. Rig karakter

Kode: `rig/`. Satu karakter = tumpukan gambar kecil yang masing-masing punya titik putar.

**Satuan.** 1 satuan = 1 pixel game. Tinggi karakter sekitar 32. Kanvas PNG 416x416 berarti 8 px per pixel game, asal pemain di (9,15).

**Urutan layer, dari belakang ke depan:**

1. lengan jauh (atas, bawah)
2. kaki dan sepatu
3. badan
4. mata putih, pupil, kelopak
5. kepala (bolong di bagian mata)
6. alis, pipi merah, mulut, aksesoris, rambut, topi
7. lengan deket

Lengan jauh **selalu** di belakang badan dan kepala, juga waktu lagi megang sesuatu. Jangan bikin jalur layer kedua buat adegan megang barang. Itu sumber bug tangan paling sering.

**Titik putar (pixel game):**

| Sendi | Kiri (deket) | Kanan (jauh) |
|---|---|---|
| Bahu | 9, 18 | 24, 18 |
| Siku | 9, 22.5 | 24, 22.5 |
| Pinggul | 11, 21 | 22, 21 |
| Pergelangan kaki | 11, 28.5 | 22, 28.5 |

Leher 16, 15.5. Pinggang 16, 25.

- Lengan dua potong. Panjang aslinya 8,4 pixel dan **gak boleh lebih dari 9,6**. Kalo tangannya gak nyampe, geser badannya, jangan lengannya yang dimelarin.
- Kaki digerakin dari telapaknya: tentuin telapak ada di mana, sudut kakinya ngikut (`plant()` di `rig2.py`).
- Rambut dan syal itu potongan lepas yang ngayun telat dikit dari badan.

**Kelopak.** Pas santai, kelopak nutup dua baris atas mata. Kebuka penuh cuma buat teriak, kaget, atau lompat. Kelopak gak boleh lewat garis kepala.

**Pupil.** 2x2 pixel game: warna iris, tengah gelap, kilau di kanan atas. Ukurannya ikut akting:

| Momen | Ukuran |
|---|---|
| Kaget | 1,25 |
| Teriak, jahat | 80% dari normal |
| Normal | 2 |
| Malu sambil senyum | 120% dari normal |
| Puppy eyes | 3 |

**Mulut.** Mulut dari file ekspresi digambar 80%, nyengir lebar 60%. Mulut nutup naik 1,25 pixel dari posisi file.

---

## 2. Gerak

Kode: `rig/motion.py`, `film/gerak.py`. Tiap gerakan itu fungsi dari waktu, jadi frame mana pun bisa digambar sendiri-sendiri.

| Gerak | Angka |
|---|---|
| Idle | putaran 6 detik |
| Jalan | satu siklus 0,80 s, langkah 3,9, kaki napak 58% dari siklus, angkat 1,5 |
| Lari | satu siklus 0,48 s, langkah 5,0, kaki napak 38%, angkat 3,3 |
| Lompat | 2,6 s, tinggi 13 |

- Kaki yang napak harus gerak **ke belakang** relatif ke badan. Kalo kebalik, karakternya keliatan jalan mundur.
- Badan maju persis sejauh langkahnya, biar kaki gak keliatan geser di lantai.
- Tiap gerak punya ancang-ancang, lewat dikit, terus tenang. Jangan berhenti mati.
- Lemparan, jatuh, dan tarikan jalannya di satu kurva yang nyambung.
- Yang nentuin durasi itu gerakannya. Jangan peres gerakan biar muat di durasi.
- Satu kejadian = satu take. Pose gak boleh loncat di tengah.

---

## 3. Akting: mata, mulut, badan

Kode: `film/alat.py` (`muka()`, `rasa()`, `baris()`), `film/tangis.py`.

**Pupil loncat, gak meluncur.** Pindah 2 sampai 5 pixel dalam 1 frame, terus ditahan 0,35 sampai 1,6 detik. Sekitar setengahnya disembunyiin di balik kedip. Dua pupil selalu geser dengan jarak yang sama persis, kalo beda jadi juling.

**Kelopak kiri dan kanan kepisah.** Miringin dikit buat emosi: ujung luar turun = sedih, ujung dalam turun = tajam. Maksimal sekitar 10 derajat, dan gak usah pake garis di kelopaknya.

**Lip sync:**

- Lima bentuk: A, E, I, U, sama M (bibir rapat). Teriak punya mulut sendiri.
- Ganti 8 sampai 9 kali per detik, langsung ganti tanpa transisi.
- Satu bentuk paling lama 0,33 detik. Kata panjang tetep gerak, gantian sama bentuk tetangganya.
- M, B, P wajib bibir rapat.

Waktu tiap kata dibaca dari `film/suara/kata.json`:

```json
[["01", "Go,", 0.60, 0.90], ["01", "go!", 0.98, 1.40]]
```

Isinya nomor kalimat, kata, mulai, selesai (detik). Contoh lengkapnya di `kata.contoh.json`.

**Badan ikut akting.** Teriak kesakitan berarti guling, meringkuk, nendang. Orang yang kebentur lantai ngedip di momen kebenturnya.

**Detail nempel terus.** Darah atau luka di muka itu bagian dari gambar kepala, jadi ikut gerak dan tetep ada di shot berikutnya.

**Air mata halus, bukan kotak pixel.** Ngumpul di tepi mata, turun ikut gravitasi (juga waktu kepalanya miring), ninggalin jejak basah, terus lepas di tepi muka.

---

## 4. Kamera

Kode: `film/ruang.py` (`Kam`), `film/alat.py` (`KB`, `KC`, `goyang`).

- Rencanain kamera dari daftar kata. Cari kata yang paling emosional, puncak gerak kameranya jatuh di situ. Kata yang tenang cukup gerak pelan.
- Zoom ke kata penting: halus tapi cepet, pake motion blur beneran.
- **Jangan getar cepet.** Buat hantaman besar cukup satu ayunan pelan yang berat terus reda (`goyang()`), sama waktu yang nahan sekitar 0,065 detik (`henti()`).
- Jangan cut antara dua angle yang hampir sama. Ukuran, tinggi, atau sisinya harus beda jelas. Cek pake `potongan.py`.
- Blur jarak harus rata. Satu benda gak boleh setengah tajem setengah blur.

**Motion blur** dibikin dengan ngegambar satu frame sampai 16 kali di waktu yang beda dikit, terus dirata-ratain. Jadi orang yang gerak cepet ikut nge-blur, bukan latarnya doang.

---

## 5. Set gua: 2.5D dari block asli

Kode: `film/blok.py`, `film/set_gua.py`, `film/ruang.py`.

Idenya kayak diorama kertas: **posisinya 3D, bendanya gambar datar.**

1. Pilih block dari database repo ini (`public/items_db.json` + `public/tilesheets/`). `katalog.py` nyetak semua block biar gampang milih.
2. Susun block jadi grid kayak di World Planner. Sambungan antar block pake aturan yang sama dari `public/autotile.js`.
3. Tiap grid jadi satu gambar, terus diberdiriin (dinding), direbahin (lantai, sisi atas jembatan), atau ditaruh lebih jauh.
4. Kameranya gerak di ruang itu. Yang deket geser lebih cepet dari yang jauh.

Sumbu: x ke kanan, y ke bawah (lantai = 0, atas = minus), z ngejauh. Sama persis kayak After Effects, jadi convert-nya gak perlu balik sumbu.

- Satu block = 32 satuan.
- Pake block yang lebih baru dan tekstur yang nyambung, jangan semua block lama.
- Lantai jangan polos. Kasih batu, kristal, tanaman, sama benda di depan kamera.
- Semua yang gantung harus punya cantolan yang keliatan. Rantai berakhir di balok, bukan di udara.
- Set cuma perlu dibangun sejauh yang keliatan kamera. Diliat dari samping emang bakal bolong, itu normal.

---

## 6. Cahaya, partikel, musuh

- Lampu punya posisi, warna, sama jangkauan. Obor kedip pelan, bukan strobo.
- Orang selalu dapet cahaya rata minimum biar mukanya kebaca di tempat gelap.
- Bayangan rapet di bawah sol. Tanpa itu, kaki keliatan ngambang.
- Gak pake rim light. Tangganya gak pernah pas sama pixel gambarnya.
- Partikel = satu gambar yang gerak atau muter utuh, atau sequence pendek 3 sampai 12 frame. Bukan pixel yang bentuknya berubah terus.
- Musuh dibikin dari sequence yang udah ada, terus diwarnain dan dikasih cahaya. Monster matanya dilenturin sedikit biar tangkainya ngayun.

---

## 7. Suara

Kode: `film/bunyi.py`, `film/telinga.py`.

- File suara utamanya dipake utuh, gak dipotong. Efek dan suasana cuma lapisan tipis di bawahnya.
- `telinga.py` "dengerin" semua file di folder SFX dan nyatet seberapa panjang, keras, gelap atau terang, dan kapan puncaknya.
- Yang ditempelin ke gerakan itu **puncak** suaranya, bukan awal filenya.
- Langkah kaki jatuh pas kaki nyentuh lantai.
- Hasilnya tiga track terpisah: voice, SFX tambahan, suasana. Di film ini voice rata-rata sekitar 14 dB di atas lapisan lainnya.

---

## 8. Render dan ngecek

Semua dijalanin dari folder `scripts/animasi/film`. Cara nyiapin folder asetnya ada di [README skrip](../scripts/animasi/README.md).

```powershell
python -X utf8 uji_semua.py
```

```powershell
python -X utf8 pratinjau.py 5
```

```powershell
python -X utf8 render.py 5
```

```powershell
python -X utf8 bunyi.py
```

```powershell
python -X utf8 jadi.py
```

| Skrip | Gunanya |
|---|---|
| `uji_semua.py` | nyoba semua shot kecil-kecil, nangkep error sebelum render lama |
| `pratinjau.py 5` | preview kecil, tiap frame ke-4 |
| `lembar.py out.png 640 9.5 27.2` | beberapa frame jadi satu lembar |
| `potongan.py out.png` | semua cut dijejerin |
| `cek_loncat.py` | nyari pose atau kamera yang loncat dalam 1 frame |
| `sinkron.py` | mulut kebuka pas suaranya bunyi atau gak |
| `render.py 5 S15` | render ulang shot S15 doang |
| `jadi.py` | gabungin gambar + suara, terus ngecek mp4 jadinya |

Dengan RAM 16 GB, 5 proses udah mentok. Jangan jalanin dua kerjaan berat barengan.

---

## 9. Convert ke After Effects

Kode: `film/ae/`. Kuncinya: **filmnya gak dilukis, tapi dicatet.** Fungsi shot yang sama dijalanin frame per frame, dan setiap perintah gambar diganti jadi "benda ini ada di posisi ini, muter segini".

| Langkah | Skrip | Hasil |
|---|---|---|
| 1. Rekam | `rekam.py` | pose, kamera, lampu, dan semua benda per frame |
| 2. Cek yang keliatan | `terlihat.py` | potongan set mana yang kepake di tiap shot |
| 3. Export gambar | `gambar.py` | PNG tajam per part, per block, per partikel |
| 4. Susun | `susun.py`, `rangka.py`, `susun2.py` | deskripsi comp, layer, dan keyframe (json) |
| 5. Bangun | `jadi.py` + `bangun.jsx` | project `.aep` |
| 6. Bandingin | `cek.py` | frame film di atas, frame AE di bawah |

```powershell
python -X utf8 ae/rekam.py
```

```powershell
python -X utf8 ae/terlihat.py
```

```powershell
python -X utf8 ae/gambar.py
```

```powershell
python -X utf8 ae/susun.py
```

```powershell
python -X utf8 ae/jadi.py "../ae/HOLD ON.aep"
```

```powershell
python -X utf8 ae/cek.py _cache/cek_ S28:150
```

### Dari film ke AE

| Di film | Di After Effects |
|---|---|
| Badan karakter | satu comp per orang per shot, part nempel ke induknya (parent) |
| Mulut, alis, pipi | sequence PNG + Time Remap, 1 detik = 1 gambar |
| Kelopak | layer sendiri, posisi Y = nutup, rotasi = miring |
| Rambut, tangkai mata monster | Bezier Warp yang digerakin satu slider |
| Dinding, lantai, jembatan | layer 3D datar di dalam precomp yang di-collapse |
| Kamera | null `RIG KAMERA` (posisi + pan) dan `KAMERA` (tilt, roll, zoom) |
| Goyangan kamera | slider di `RIG KAMERA`, kepisah dari gerakan utamanya |
| Lampu | point light, falloff smooth |
| Cahaya rata | ambient light |
| Kabut jauh | Tint di grup set yang jauh |
| Blur jauh | Gaussian Blur di grup set yang jauh |
| Asap | layer dengan expression yang ngikut null `EMITER ASAP` |
| Bloom, kontras, vinyet, grain | adjustment layer di `MASTER` |

### Keyframe-nya sedikit, bukan satu per frame

Rekamannya punya nilai di tiap frame. `kunci.py` nyari kurva sepanjang mungkin yang masih pas sama nilai itu (toleransinya sekitar 0,12 derajat buat rotasi badan). Satu potong kurva = satu kubik, dan itu persis bentuk yang digambar AE kalo influence keyframe-nya 33,33%. Nilai yang emang loncat, kayak pupil dan mulut, jadi hold keyframe.

### Biar cahayanya mirip

Angka ini hasil ngukur frame film lawan frame AE, bukan kira-kira:

| Setelan | Nilai |
|---|---|
| Warna project | 32 bpc |
| Renderer | Classic 3D |
| Jarak falloff lampu | 0,62 dari jangkauan lampu di film |
| Intensity lampu | 85% dari kekuatan di film |
| Diffuse karakter | 50 |
| Diffuse monster | 45 |
| Layer yang nyala sendiri | Accepts Lights mati, mode Add |
| Bloom | tiga lapis: opacity 32, 27, 16 |

Terang karakternya dikoreksi pake efek Exposure `TERANG TOKOH` di tiap shot.

### Siapa nutupin siapa

Di film, benda digambar dari jauh ke deket pake satu titik per benda. AE ngurutin layer 3D dari kedalaman aslinya, jadi hasilnya bisa beda. Solusinya: benda digeser maju ke arah kamera sambil dikecilin dengan rasio yang sama. Di layar gak keliatan berubah, tapi urutannya jadi bener (`tarik()` di `susun.py`).

### Versi ringkas: sedikit comp

Satu comp per shot gampang dicek, tapi capek diedit: project-nya jadi 139 comp. `gabung.py` ngerapiin hasil `susun.py` jadi 23 comp: 5 adegan panjang, satu comp per orang buat seluruh film, dan sisanya set yang dipake bareng.

```powershell
python -X utf8 ae/gabung.py
```

```powershell
python -X utf8 ae/cek_gabung.py
```

```powershell
python -X utf8 ae/jadi2.py "../ae/HOLD ON (ringkas).aep"
```

- **Pembagian adegannya** ada di daftar `ADEGAN` di `gabung.py`. Ganti itu kalo filmnya beda.
- **Satu kamera per adegan.** Keyframe terakhir tiap shot jadi hold, jadi gak ada gerakan yang nyebrang cut.
- **Lompatannya setengah frame sebelum cut.** Motion blur ngintip ke antara dua frame. Kalo lompatnya pas di cut, frame pertama shot baru kecampur shot lama.
- **Layer yang gak kepake di suatu shot** opacity atau intensity-nya 0, bukan dihapus.
- **Pecahan, debu, dan asap** jadi shy, biar timeline-nya kebaca.
- **`cek_gabung.py`** nyocokin angka tiap layer sama versi per shot, termasuk di seperempat frame sebelum dan sesudahnya. Harus `masalah 0`.

### Hasil akhirnya

139 comp, sekitar 5.500 layer, 33 kamera, 361 lampu, 46.909 keyframe, 3 track audio, 0 video, tanpa plugin luar. Pose, timing, dan kameranya ikut data film. Cahaya, kabut, dan blur bikinan AE sendiri, jadi mirip tapi **gak identik per pixel**. Render penuh di 32 bpc kira-kira 4 detik per frame.

Versi ringkasnya: 23 comp, 2.223 layer, 5 kamera, 103 lampu. Di 32 frame yang dibandingin, bedanya sama versi per shot cuma 0,2 sampe 0,7 dari 255.

---

## 10. Jebakan After Effects

- **Precomp 3D yang di-collapse terus dikasih efek jadi rata.** Kedalamannya ilang, jadi benda di belakangnya harus jadi grup sendiri di bawahnya.
- **`AfterFX.exe -r` gak ngapa-ngapain kalo AE udah kebuka.** Makanya ada `server.jsx`, skrip yang nungguin kerjaan dari `jalan.sh`.
- **Kalo kerjaannya gak pernah selesai**, cari jendela dialog yang lagi kebuka di AE.
- **Tutup project sebelum export PNG ulang** (`bash ae/jalan.sh tutup.jsx`). AE yang baca file setengah jadi bakal macet.
- **`jadi.py`, `jadi2.py`, `tutup.jsx`, dan `keluar.jsx` nutup project yang lagi kebuka tanpa nyimpen.** Simpen kerjaan kamu dulu.
- **Skrip butuh izin nulis file.** Nyalain di Preferences > Scripting & Expressions > Allow Scripts to Write Files and Access Network.
- **Easy Levels gak bisa dikasih keyframe lewat skrip.** Pake Exposure.
- **Nilai di atas putih** bikin warna kepotong waktu di-export. Potong per channel dulu.
- **Sequence gak selalu mulai dari 0.** Catet nomor awalnya buat Time Remap.
- **Time Remap udah punya dua keyframe bawaan.** Jadi keyframe ke-1 yang kamu set bukan nomor 1. Cari nomornya dari waktu (`nearestKeyIndex`), jangan dari urutan.
- **Warna dan posisi cuma punya satu ease**, walaupun nilainya 3 atau 4 angka.
- **Jangan matiin AE paksa.** Pake `bash ae/jalan.sh keluar.jsx`.
- **Custom View bukan tampilan film.** Balikin ke Active Camera, baru nilai gambarnya.

---

## 11. Checklist sebelum film dikasih liat

- [ ] Tangan dan muka diliat gede satu-satu, bukan dari lembar kecil
- [ ] Lengan jauh di belakang badan, gak ada lengan yang melar
- [ ] Benda yang dipegang beneran nyentuh jari
- [ ] Pupil keliatan, dua-duanya geser sama
- [ ] Kaki napak, gak ada yang tenggelem di lantai
- [ ] Yang gantung ada cantolannya
- [ ] Gak ada dua angle mirip yang di-cut
- [ ] Gak ada getaran kamera cepet
- [ ] Puncak kamera pas di kata yang penting
- [ ] Puncak suara pas di puncak gerak
- [ ] Ukuran, fps, dan durasi mp4 dicek dari file jadinya

---

Growtopia dan aset gamenya punya Ubisoft / Robinson Technologies. Repo ini project fan. Aset animasi, file suara, dan project `.aep`-nya gak ikut di-upload. Atribusi pembuat: lihat [NOTICE.md](../NOTICE.md).
