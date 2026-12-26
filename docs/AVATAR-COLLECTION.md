# Avatar + gesture collection (part 1 of 4)

China-style systems (e.g. Luo Yonghao's Baidu avatar) ship a face/body
with lip-sync and thousands of pre-made hand gestures. This is the free
equivalent collected for a Core i3 / 16GB PC with **no GPU**, checked
2026-12-26. Model files are not bundled — download from the source and
accept its terms yourself (`python src/install_avatar_assets.py` guides
you; folders in `assets/avatar/`).

## What runs today, free, on this PC

1. **Built-in animated SVG avatar** (default) — mouth follows voice RMS
   amplitude, blinking/bobbing, plus the gesture library below.
2. **Gesture library** — `config/gestures.json`: 48 named gestures
   (wave, point_product, point_price, point_down, thumbs_up,
   count_one/two/three, hold_product_left/right/both, welcome_bow,
   explain_*, demo gestures, phone_call, cash_cod, goodbye, …), each
   with duration/repeat and arm/head/body transform parameters.
   The stage auto-plays the gesture mapped to the segment type
   (hook→wave, price→point_price, cta→point_down, faq→answer_point…)
   and the controller has a button per gesture. Add rows to grow it —
   this is our editable stand-in for the 8,000-gesture library.

## Collected avatar sources

| Source | What | Licence (checked 2026-12-26) | Size / hardware | Install |
|---|---|---|---|---|
| Live2D Cubism sample models (Koharu & Haruto, Hiyori, Mao, simple model…) https://www.live2d.com/en/learn/sample/koharu-haruto/ · terms https://www.live2d.com/eula/live2d-sample-model-terms_en.html · licence https://www.live2d.com/eula/live2d-free-material-license-agreement_en.html | 2D rigged characters with motions/expressions, made for avatars | Free Material License + Sample Data terms: general users / small-scale enterprise (annual sales < ¥10M) may use commercially; some characters must not be redesigned (e.g. Hiyori, Miara); required copyright notice in description: "This content uses sample data owned and copyrighted by Live2D Inc. …" Do **not** redistribute raw files in this repo | Small (MBs); runs in browser/VTube Studio on i3 | Accept terms on the sample page, download zip → `assets/avatar/live2d/`; drive with VTube Studio (free tier) or Cubism SDK web |
| VRoid Studio + VRoidPreset A–Z samples https://vroid.pixiv.help/hc/en-us/articles/4402394424089-VRoidPreset-A-Z · guidelines https://vroid.com/en/studio/guidelines | Make your own 3D anime character, export VRM; preset samples included | Sample presets: anyone may use for-profit or not, no credit needed, edit/redistribute allowed, but may not resell the sample files themselves; models you create: commercial streaming allowed (special-clause items excluded); not CC0 | VRoid Studio free (Windows/macOS/iPad); VRM file ~10–30MB typical; render in VSeeFace/Warudo on i3 at low settings | Install VRoid Studio → create/open preset → export `.vrm` → `assets/avatar/vrm/` |
| VRoid CC0 beta samples (Sendagaya Shibu/Shino, Sakurada Fumiriya, Vivi, Vita, Victoria Rubin) via https://shapeweld.com/free-vrm-models/vroid-samples | Ready VRM files | CC0 per pixiv FAQ (copyright waived) — redistribution allowed | VRM 0.x files, small | Download → `assets/avatar/vrm/` |
| Microsoft Rocketbox https://github.com/microsoft/Microsoft-Rocketbox | 115 realistic rigged humans, facial blendshapes (ARKit/FACS), 417 animations | MIT (© 2020 Microsoft) — use/change/sell/redistribute, keep licence notice | Original FBX + 4K textures are large (hundreds of MB for the set); take one avatar, downscale textures for i3 | Download one avatar → `assets/avatar/rocketbox/` with licence file |
| Quaternius characters/animations https://shapeweld.com/free-vrm-models | Low-poly people + animation library | CC0 (check each pack page; some newer kits use QAL — no asset reselling) | Small GLB/FBX | Download pack → convert/use in Blender/three.js |
| Ready Player Me | Photo-to-avatar GLB | **Avoid for selling**: website avatars were CC BY-NC-SA (non-commercial), animation library only licensed for use with RPM avatars and no redistribution; service shut down Jan 2026 per multiple 2026 sources | — | Do not build on this |
| MediaPipe Face Landmarker https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker | 478 face landmarks + 52 blendshapes from webcam (drive a VRM/Live2D with your own face) | Apache-2.0 (code and models) | ~3.7MB model, CPU/WASM in browser | Future option: webcam tracking page; not needed for script loop |

## Lip-sync backends (photo/video + audio → talking mouth)

| Backend | Licence | Hardware | Verdict here |
|---|---|---|---|
| SadTalker https://github.com/OpenTalker/SadTalker | Apache-2.0 code (non-commercial restriction removed; check GFPGAN/facexlib deps) | GPU: ~4GB VRAM at 256px, ~8GB at 512px+GFPGAN; install ~7.7GB; free Colab route exists | **Recommended offline path**: render clips on Colab/GPU, play as `prerendered_video`. Already wired (`src/render_talking_head.py`) |
| MuseTalk https://github.com/TMElyralab/MuseTalk | MIT code + trained model commercially usable (bundled deps have own licences) | Real-time 30fps+ on V100; fp16 on 4GB laptop GPU is slow (minutes per clip) | Best quality re-sync if a GPU appears; offline render meanwhile |
| Wav2Lip https://github.com/Rudrabha/Wav2Lip | **Non-commercial only** (LRS2-trained; commercial use prohibited) | Light, <4–6GB VRAM | Do not use for selling |
| LiveTalking https://github.com/lipku/LiveTalking | Apache-2.0 | RTX 3060+ for real-time Wav2Lip/MuseTalk modes | Architecture idea source; needs GPU we don't have |

## Recommended free path for Sajib

1. Now: built-in SVG avatar + 48-gesture library (zero download, i3).
2. Nicer face, still free: Live2D sample (Koharu/Haruto) in VTube Studio
   as an OBS source next to our stage, with the Live2D notice in the
   description — or your own VRoid character if you want a unique face.
3. Realistic talking head: SadTalker render on free Colab from one
   portrait + the Edge TTS audio, saved to `assets/avatar/prerendered/`.
