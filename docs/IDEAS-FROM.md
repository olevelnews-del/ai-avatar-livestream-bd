# Ideas borrowed from other GitHub repos (no code copied)

This project re-implements *ideas and architecture* in original code.
No source code, model weights, or assets were copied from the repos below.
Licenses checked on GitHub, 26 Dec 2026.

| Repo | License | Idea taken | How it appears here |
|---|---|---|---|
| [lipku/LiveTalking](https://github.com/lipku/LiveTalking) | Apache-2.0 | Modular pipeline (text → TTS → avatar → stream), queued speech segments, interrupt/priority messages that jump the queue | `src/serve.py` priority queue: interrupt (100) > FAQ (50) > operator message (10) > script loop (0); stage cuts in on interrupt |
| [xszyou/Fay](https://github.com/xszyou/Fay) | GPL-3.0 | Controller panel, script library, knowledge-base answers | `web/control.html` operator panel; `config/faq.json` knowledge answers. **GPL: idea only, zero code reuse** |
| [Kedreamix/Linly-Talker](https://github.com/Kedreamix/Linly-Talker) | MIT | EdgeTTS inside a talking-avatar system; FAQ-style auto-reply rules | Edge TTS Bangla voices (`src/tts_cache.py`); keyword FAQ matching in Bangla/English/Banglish (`src/core.py`) |
| [OpenTalker/SadTalker](https://github.com/OpenTalker/SadTalker) | Apache-2.0 | Photo + audio → talking-head video, offline | Optional pluggable backend `src/render_talking_head.py`; stage plays `prerendered_video` when set. SadTalker itself is not bundled |
| [garycaogan/gary-ai-live-avatar](https://github.com/garycaogan/gary-ai-live-avatar) | MIT | Product demo rotation, price/offer cards, order CTA on screen | `config/products.json` rotation each script loop; price/offer card + WhatsApp order bar always visible |
| [rany2/edge-tts](https://github.com/rany2/edge-tts) | see upstream | Microsoft Edge online TTS from Python, no API key | The one real dependency (`requirements.txt`), used as a library |

## Why not just run those repos?

Realistic real-time digital humans (LiveTalking, Fay, Linly-Talker) need a
GPU or paid cloud rendering. This repo is the free semi-manual version for
a normal PC (Core i3 / 16GB, no GPU): Edge TTS voice + animated avatar
whose mouth follows audio amplitude + real product demo video + OBS,
with a human managing comments and WhatsApp orders.

Upgrade path when sales prove it: pre-render SadTalker clips offline
(overnight / borrowed GPU), or LiveTalking on a GPU machine — the queue,
controller, FAQ and product config here carry over unchanged.
