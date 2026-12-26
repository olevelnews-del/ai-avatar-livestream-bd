# OBS setup (free)

## 1. Prepare voice and stage
```bash
pip install -r requirements.txt
python src/generate_voice.py
python src/serve.py
```
Test in browser: http://127.0.0.1:8765 — click once to start avatar + voice.
Operator controller: http://127.0.0.1:8765/control (interrupt message,
FAQ answer queue, pause, next product, scene switch).

## 2. OBS scene
1. Install OBS Studio (free) and VLC (free, 64-bit).
2. Scene "Avatar Live": add Browser Source, URL http://127.0.0.1:8765,
   width 1280, height 720. Right-click > Interact, click once to start audio.
3. Optional Scene "Human Live": webcam + microphone for peak-hour real live.
4. Settings > Output: 720p, 30fps, bitrate 2500-4000 kbps (test upload speed).

## 3. Go live
- YouTube: Studio > Create > Go Live > stream key into OBS Settings > Stream.
  Label title/description honestly, e.g. "AI Avatar Live | Replay".
  Stream key is a password; never show or share it.
- Facebook: Live Producer stream key. Mark pre-recorded parts as pre-recorded;
  do not use Facebook Live for endless looping. Use it for real human live
  in the evening (about 7pm-1am Dhaka) and answer comments manually.
- TikTok: real live only, no recordings.

## 4. Manual operation
- One person watches comments, replies, moves buyers to WhatsApp,
  confirms order/stock/COD/delivery. The avatar never confirms an order.
- Controller page /control is the main tool. Stage hotkeys (click stage
  first): 1 avatar, 2 demo, 3 FAQ, 4 order, N next, Space pause.
- Daily log: viewers, comments, WhatsApp messages, paid orders, returns.
- Stop stream immediately if stock ends, price changes, or a warning arrives.
