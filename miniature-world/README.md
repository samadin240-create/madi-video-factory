# MADI Miniature World Studio

Modul produksi animasi 3D penuh yang terpisah dari komposisi Remotion lama.

## Pilot
- Episode: The Tiny Builders
- Resolusi: 1920x1080
- Frame rate: 24 fps
- Preview cloud: 5 detik (120 frame)
- Final cloud: 60 detik (1440 frame)
- Engine: Blender Eevee Next
- Output: MP4 H.264 + file proyek .blend

## Struktur
- `config/pilot.json`: konfigurasi episode
- `blender/build_pilot.py`: generator scene Blender
- `scripts/render_local.sh`: render lokal jika Blender dan FFmpeg tersedia
- `.github/workflows/miniature-world.yml`: render cloud manual

## Jalankan dari Termux
Termux hanya menjadi terminal kendali. Rendering final disarankan di GitHub Actions, bukan di Android.

```bash
git pull origin main
bash miniature-world/scripts/render_local.sh preview
```

## Cloud render
Buka Actions → MADI Miniature World Render → Run workflow.
Pilih Preview untuk 5 detik atau Final untuk 60 detik. Hasil video dan file .blend diunggah sebagai artifact.

## Batasan pilot awal
Scene pertama menggunakan geometri prosedural sederhana sebagai blockout 3D. Ini membuktikan jalur build-render-upload, belum merupakan kualitas karakter film final. Tahap berikutnya adalah mengganti blockout dengan model karakter, rig, tekstur, dan animasi yang lebih matang.
