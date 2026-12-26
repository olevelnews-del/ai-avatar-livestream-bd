# AI Avatar Livestream BD (Semi-Manual, Free)

China-style AI avatar live selling, adapted for Bangladesh with free tools.
The avatar talks with Microsoft Edge TTS (Bangla voices), products rotate
with price/offer cards, FAQ comments get queued answers, and a human
operator manages comments and WhatsApp orders from a controller panel.
Runs on a normal PC (Core i3 / 16GB, **no GPU**), zero API cost.

Ideas borrowed (architecture only, no code copied) from LiveTalking,
Fay, Linly-Talker, SadTalker and gary-ai-live-avatar — see
[docs/IDEAS-FROM.md](docs/IDEAS-FROM.md).

## The 4 collections (China-style avatar system, free version)

1. **Avatar + gestures** — animated avatar with lip-sync (mouth follows
   voice) and a 48-gesture library (`config/gestures.json`) auto-played
   per segment type + controller buttons. Free avatar sources collected
   with licences (Live2D samples, VRoid/VRM, Rocketbox MIT, SadTalker/
   MuseTalk lip-sync): [docs/AVATAR-COLLECTION.md](docs/AVATAR-COLLECTION.md)
2. **Voice** — Edge TTS Bangla (Nabanita/Pradeep + bn-IN voices) with
   per-segment delivery presets (`config/voices.json`); voice-clone
   options researched honestly (none speaks Bangla yet):
   [docs/VOICE-COLLECTION.md](docs/VOICE-COLLECTION.md)
3. **Script chunks** — 112 rotating Bangla lines (hook/intro/demo/price/
   trust/Q&A/CTA/urgency/transition/closing) in
   `config/script-library.json`, no repeat until a category is exhausted;
   enable per product with `"use_script_library": true`:
   [docs/SCRIPT-LIBRARY.md](docs/SCRIPT-LIBRARY.md)
4. **Product knowledge** — searchable product KB (the 13,000-product
   idea, scaled) answering comments before the general FAQ; CSV import
   for thousands of products: [docs/PRODUCT-KB.md](docs/PRODUCT-KB.md)

## Architecture

```
 config/products.json ─┐   script segments per product (rotation)
 config/faq.json ──────┤   keyword FAQ answers (bn / en / Banglish)
 controller /control ──┘   operator: interrupt msg, pause, next product
            │
            ▼
   priority queue          interrupt 100 > FAQ 50 > message 10 > script 0
            │
            ▼
   Edge TTS (cached MP3)   bn-BD-NabanitaNeural / bn-BD-PradeepNeural
            │              subtitle-only fallback if TTS unreachable
            ▼
   stage  /  (1280x720)    animated avatar, mouth follows audio RMS,
            │              product card + demo + WhatsApp CTA, AI label
            ▼
   OBS Browser Source ──►  YouTube / Facebook (labelled honestly)
```

## Quick start

```bash
pip install -r requirements.txt
python src/generate_voice.py     # pre-make all voice MP3s (cached)
python src/serve.py              # stage + controller
```

- Stage (add as OBS Browser Source, 1280x720): http://127.0.0.1:8765/
- Controller (operator, second tab/monitor): http://127.0.0.1:8765/control
- Windows shortcut: double-click `start.bat` (after the pip install).

Edit `config/products.json` (products, prices, WhatsApp, script lines)
and `config/faq.json` (comment keywords → spoken answer), then press
**Config reload** in the controller. Re-run `generate_voice.py` after
changing script text. Full OBS steps: [docs/OBS-SETUP.md](docs/OBS-SETUP.md).

## What the operator can do live

- **এখনই বলাও (interrupt)** — typed line cuts the current segment and is
  spoken immediately (e.g. answering a named commenter).
- **Queue** — line plays after the current segment.
- **FAQ box** — paste a comment ("দাম কত?"); matching answer is queued
  at FAQ priority. No match = answer manually, add it to `faq.json`.
- Pause/resume, next product, jump to a product, scene switch, clear queue.
- Stage hotkeys (click stage first): `1` avatar `2` demo `3` FAQ
  `4` order `N` next `Space` pause.

## Avatar backends

1. **Animated (default)** — SVG avatar, mouth synced to voice amplitude,
   blinking/bobbing. Free, real-time, any PC.
2. **Pre-rendered talking head (optional)** — SadTalker-style offline
   render: `python src/render_talking_head.py` explains the setup;
   set `prerendered_video` per product and the stage plays the clip.
   Needs a GPU for practical render times; never render live.

## Rules (do not remove)

- AI label stays on screen. Never claim a recording/replay is live.
- No fake viewers/comments, no copyrighted music, no price/stock claim
  without stock in hand. Stop the stream if stock ends or price changes.
- The avatar never confirms an order — a human confirms on WhatsApp.
- edge-tts uses Microsoft's unofficial Edge read-aloud endpoint: free
  today, may change. Cached MP3s keep the stream running regardless.
- Server binds to 127.0.0.1 only. Do not expose it to the internet.
- Run **one** stage instance (segments are handed to whoever asks first).

## Layout

- `src/serve.py` — stage + controller server, priority queue API (stdlib)
- `src/core.py` — queue, FAQ matching, config loading (unit-tested)
- `src/tts_cache.py` — Edge TTS synthesis with disk cache
- `src/generate_voice.py` — pre-generate all script + FAQ voice files
- `src/render_talking_head.py` — optional SadTalker backend helper
- `web/index.html` — avatar stage for OBS · `web/control.html` — operator
- `config/` — products/script/FAQ you edit · `assets/demo/` — demo media
- `audio/` — generated MP3s (gitignored) · `tests/` — `python -m unittest`
- `docs/IDEAS-FROM.md` — credits/licenses · `docs/OBS-SETUP.md` — OBS
- `config/gestures.json` · `config/voices.json` ·
  `config/script-library.json` · `config/product-kb.example.json` ·
  `config/products.sample.csv` — the 4 collections
- `src/import_products.py` — CSV → product KB ·
  `src/install_avatar_assets.py` — avatar download guide/check
- `assets/avatar/` — downloaded models go here (gitignored, not bundled)

## License

MIT — see [LICENSE](LICENSE). Upstream idea sources keep their own
licenses (notably Fay is GPL-3.0: idea only, no code taken).
