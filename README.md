# stickman-render

Render video contoh stickman B10 "Sinyal penuh, tapi video muter terus?"
(1080x1920, 30fps, 25,7 detik) lewat GitHub Actions.

- Workflow: `.github/workflows/render-stickman.yml`
  (trigger: push ke `stickman/**` atau workflow itu sendiri, atau manual
  lewat tab Actions > Render Stickman > Run workflow).
- Hasil: Release `stickman-<run_number>` berisi `stickman-b10-sinyal.mp4`.
- Kode animasi: `stickman/animation/` (entry: `render.py`, cerita: `story.py`,
  caption: `caption.json`). Audio + font disimpan base64 terpecah di
  `stickman/assets-b64/` (lihat `MANIFEST.txt`) karena push hanya UTF-8;
  workflow men-decode-nya sebelum render.
- Mix audio: `stickman/mix-spec.json` + `stickman/scripts/b-audio-mixer.mjs`,
  mux: `stickman/scripts/b-mux.mjs`. Kredit audio: `stickman/CREDITS-audio.md`
  (BGM "Cipher" Kevin MacLeod, CC-BY 4.0 — wajib kredit di deskripsi video).
