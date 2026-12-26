#!/usr/bin/env python3
"""Pre-generate Bangla voice MP3s for every product script + FAQ answer.

Free Microsoft Edge TTS (edge-tts package, no API key).
Voices: bn-BD-NabanitaNeural (female), bn-BD-PradeepNeural (male).
Run before streaming so the live loop never waits on the network:
    python src/generate_voice.py [--force]
Cached files in audio/ are reused; only changed lines regenerate.
"""
import hashlib
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import core
import tts_cache

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "audio" / "manifest.json"


def main():
    force = "--force" in sys.argv
    catalog = core.load_catalog()
    segments = core.all_segments(catalog, core.load_faq())
    manifest = {}
    if MANIFEST.exists():
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    failed = []
    voices = core.load_voices()
    for seg in segments:
        preset = core.voice_preset(core.segment_type(seg), voices)
        rate = seg.get("rate", preset["rate"])
        pitch = seg.get("pitch", preset["pitch"])
        volume = seg.get("volume", preset["volume"])
        key = hashlib.sha256(
            f"{catalog['voice']}|{rate}|{pitch}|{volume}|{seg['text']}".encode()
        ).hexdigest()[:12]
        filename = f"{seg['id']}.mp3"
        out = ROOT / "audio" / filename
        if not force and manifest.get(seg["id"], {}).get("key") == key and out.exists():
            print(f"cached  {filename}")
            continue
        if force and out.exists():
            out.unlink()
        print(f"tts     {filename}  ({catalog['voice']})")
        result = tts_cache.synthesize(seg["text"], catalog["voice"], rate,
                                      filename=filename, pitch=pitch,
                                      volume=volume)
        if result is None:
            failed.append(filename)
            continue
        manifest[seg["id"]] = {"key": key, "file": filename,
                               "scene": seg.get("scene", "avatar")}
    MANIFEST.parent.mkdir(exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                        encoding="utf-8")
    print(f"done: {len(segments) - len(failed)}/{len(segments)} segments ready")
    if failed:
        print("FAILED (check internet, retry):", ", ".join(failed))
        print("Stage still runs subtitle-only for those lines.")
        sys.exit(1)


if __name__ == "__main__":
    main()
