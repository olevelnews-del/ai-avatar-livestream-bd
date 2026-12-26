# AI Avatar Livestream BD (Semi-Manual, Free)

China-style AI avatar live selling, adapted for Bangladesh with free tools.
The avatar talks with Microsoft Edge TTS (Bangla voices), products rotate
with price/offer cards, FAQ comments get queued answers, and a human
operator manages comments and WhatsApp orders from a controller panel.
Runs on a normal PC (Core i3 / 16GB, **no GPU**), zero API cost.

Ideas borrowed (architecture only, no code copied) from LiveTalking,
Fay, Linly-Talker, SadTalker and gary-ai-live-avatar — see
[docs/IDEAS-FROM.md](docs/IDEAS-FROM.md).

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

## License

MIT — see [LICENSE](LICENSE). Upstream idea sources keep their own
licenses (notably Fay is GPL-3.0: idea only, no code taken).
