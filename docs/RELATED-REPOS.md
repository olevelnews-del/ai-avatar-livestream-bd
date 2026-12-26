# Related GitHub repos (checked 26 Dec 2026)

| Repo | Stars | What it does | Fit for Sajib's PC (i3/16GB, no GPU) |
|---|---|---|---|
| lipku/LiveTalking | ~12.2k | Real-time interactive streaming digital human | Needs GPU for real-time rendering; future upgrade |
| OpenTalker/SadTalker | ~14.3k | Photo + audio to talking-head video, offline | GPU recommended; can pre-render clips slowly |
| xszyou/Fay | ~13.7k | Digital human assistant framework | Heavy; complex setup |
| Kedreamix/Linly-Talker | ~3.5k | Digital human conversation system, EdgeTTS inside | GPU for avatar rendering |
| garycaogan/gary-ai-live-avatar | ~760 | Douyin AI streamer toolkit, cloud Vidu rendering | Cloud rendering costs money per hour |
| rany2/edge-tts | — | Microsoft Edge online TTS from Python, no API key | Used in this repo; free Bangla voices |
| abus-aikorea/voice-pro | ~13.6k | TTS + voice cloning WebUI | Optional later for voice work |

Conclusion: China-style realistic real-time digital human needs GPU or paid
cloud rendering. This repo is the free semi-manual version that runs on a
normal PC today: Edge TTS voice + animated avatar stage + real product demo
video + OBS. Upgrade path when orders prove it: pre-render talking-head
clips with SadTalker, or LiveTalking with a GPU/cloud.
