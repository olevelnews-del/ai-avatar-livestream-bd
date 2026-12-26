# Voice / TTS collection (part 2 of 4)

Checked 2026-12-26. Config: `config/voices.json` (voices + per-segment
delivery presets, wired into `generate_voice.py` and the live server).

## What runs today: Microsoft Edge TTS (free)

Bangla voices on the Edge read-aloud endpoint (via the `edge-tts`
package, no API key; unofficial endpoint, may change — cached MP3s keep
the stream running):

| Voice | Locale | Gender | Use |
|---|---|---|---|
| `bn-BD-NabanitaNeural` | bn-BD | female | **Default** — Bangladesh accent |
| `bn-BD-PradeepNeural` | bn-BD | male | Bangladesh accent, male presenter |
| `bn-IN-TanishaaNeural` | bn-IN | female | Kolkata accent — only if wanted |
| `bn-IN-BashkarNeural` | bn-IN | male | Kolkata accent — only if wanted |
| `en-US-JennyNeural` / `en-US-GuyNeural` | en-US | f/m | English lines only |

Delivery presets per segment type (`config/voices.json` → `presets`):
hook +8% rate/+4Hz pitch (energetic), demo −4% (followable), price −6%
(clear), trust −4%/−2Hz (calm), cta/order +10%/+6Hz (urgent), urgency
+12%, closing −4%. A segment may override with its own
`rate`/`pitch`/`volume` fields. Voice files are pre-generated per
segment with its preset, so the live loop never waits on the network.

## Voice cloning options researched (honest Bangla assessment)

**None of the free cloners natively speaks Bangla.** That is the key
fact. Edge TTS Bangla remains the voice; cloning is a future upgrade
only if a Bangla-capable model appears or for English lines.

| Tool | Licence | Languages | Hardware | Bangla? |
|---|---|---|---|---|
| OpenVoice V2 https://github.com/myshell-ai/OpenVoice | MIT code + weights, commercial OK | EN/ES/FR/ZH/JP/KR (MeloTTS base) | Small: ~340MB weights, CPU possible slow, ~1–4GB VRAM GPU comfy; Python 3.9-era deps | No Bangla base speaker. Tone-colour conversion of Bangla audio is experimental/unverified |
| Coqui XTTS v2 https://huggingface.co/coqui/XTTS-v2 | Weights CPML **non-commercial only** (Coqui shut down; no commercial licence to buy) | 17 (incl. Hindi, Arabic; no Bangla) | ~2.1GB weights, GPU recommended, CPU slow | No — and licence blocks selling use |
| GPT-SoVITS https://github.com/RVC-Boss/GPT-SoVITS | MIT code; base models on HF marked MIT | ZH/EN/JP/KO/Cantonese | Inference 4–6GB+ VRAM, fine-tune 8–14GB; checkpoints ~5.3GB full set | No Bangla phonemizer |
| Fish Speech / Fish Audio S2 https://github.com/fishaudio/fish-speech | Code: Fish Audio Community License (commercial free only under $500k revenue, no hosted service); S2-Pro weights: Research License **non-commercial** | 80+ claimed, tier-1 EN/ZH/JP | S2-Pro needs ~24GB VRAM; older 1.5 ~4GB | Bangla quality unverified; licence + GPU make it unsuitable now |

## Practical voice plan

1. **Now**: Edge TTS Nabanita/Pradeep + presets above. Free, Bangla,
   runs on the i3 (synthesis is online; playback is cached MP3).
2. **Your own voice without cloning**: record yourself reading the
   script chunks (phone recorder, quiet room), save as
   `audio/<segment-id>.mp3` — the stage prefers pre-made files. Most
   trustworthy "clone" available today, zero licence risk.
3. **If cloning later**: only clone your own voice or a voice with
   written consent; keep the AI label on screen; re-check the licence
   of the exact weights before any commercial stream.
