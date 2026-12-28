# Skrip animasi + converter After Effects

Dibuat oleh **Raey ([@araeys](https://github.com/araeys))**. Penjelasan caranya ada di [docs/ANIMASI-DAN-AFTER-EFFECTS.md](../../docs/ANIMASI-DAN-AFTER-EFFECTS.md).

| Folder | Isi |
|---|---|
| `rig/` | rig karakter, gerakan dasar, dan ceknya |
| `film/` | set, kamera, shot, suara, dan render film HOLD ON |
| `film/ae/` | film jadi project After Effects yang bisa diedit |

## Yang gak ada di sini

Skripnya bisa dibaca semua, tapi **gak langsung jalan setelah clone**. Gambar rig, sequence partikel, voice over, waktu katanya, SFX, sama overlay-nya gak di-upload. Yang udah ada di repo cuma tilesheet dan database item di `public/`.

## Nyiapin

Yang dipake: Python 3.12, ffmpeg, dan Git Bash. After Effects 2026 cuma perlu buat `film/ae/`.

```powershell
pip install numpy opencv-python pillow numba scipy
```

Taruh bahannya di `data/animasi/` (di-ignore git), atau tunjuk folder lain lewat environment variable:

| Bahan | Tempat bawaan | Variable |
|---|---|---|
| PNG rig, ekspresi, sequence, background | `data/animasi/aset/` | `GT_ASET` |
| Efek suara | `data/animasi/sfx/` | `GT_SFX` |
| Voice over | `data/animasi/suara.mp3` | `GT_SUARA` |
| Overlay (`.npy` dari `siap_overlay.py`) | `data/animasi/overlay/` | `GT_OVERLAY` |

Terus:

1. Salin `film/suara/kata.contoh.json` jadi `kata.json`, isi pake waktu kata dari voice over kamu.
2. Jalanin `python -X utf8 telinga.py` sekali biar folder SFX-nya kecatet.
3. Jalanin `python -X utf8 uji_semua.py`. Kalo lolos, baru render.

Semua skrip film dijalanin dari folder `film/`. Hasilnya (mp4, stem, `.aep`, cache) jatuh di `scripts/animasi/` dan gak ikut ke git.

After Effects ada di folder lain? Isi variable `AFX` dengan path `AfterFX.exe`-nya.
