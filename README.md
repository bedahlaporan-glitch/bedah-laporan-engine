# Bedah Laporan — mesin video

Mesin render video channel Bedah Laporan (YouTube @bedah_laporan, TikTok @bedah.laporan).

## Isi
| File | Fungsi |
|---|---|
| `bedah_engine.py` | Renderer panel animasi 1920×1080 / Shorts 1080×1920, backsound, mix audio (v2.2) |
| `illus.py` | Ilustrasi bergerak. Kind: train, consist, power, terrain, atp, rain, wind, object, quake, occ, speed, grid, money, subsidi, pump (v4, 20 Des 2026) |
| `inworld_fill.py` | Narasi Inworld TTS (suara Rizky, inworld-tts-1.5-max) |
| `peta_indonesia.json` | Poligon peta untuk elemen `map` |
| `setup.sh` | Cek dependensi dan kompilasi |
| `scripts/` | Contoh spec (D1 Subsidi BBM) dan pembuat thumbnail |

## Pakai di sesi cloud
```bash
git clone https://github.com/<akun>/bedah-laporan-engine.git eng
cd eng && bash setup.sh
INWORLD_KEY_FILE=/path/key python3 -I inworld_fill.py spec.json ../out
python3 -I bedah_engine.py preview spec.json ../out
python3 -I bedah_engine.py build spec.json ../out
```

## Aturan
- API key TIDAK PERNAH disimpan di repo (lihat `.gitignore`). Simpan di file berizin 600 di luar repo.
- Format spec dan aturan animasi: lihat docstring di awal `bedah_engine.py`.
- Kind ilustrasi baru ditambahkan di akhir `illus.py` dengan membungkus fungsi `scene` lama.
