#!/usr/bin/env python3
"""Edge TTS synthesis with an on-disk cache.

Free Microsoft Edge online TTS via the edge-tts package, no API key.
Bangla voices: bn-BD-NabanitaNeural (female), bn-BD-PradeepNeural (male).
Cached MP3s keep the stream running if TTS is unreachable; callers must
handle a None result (subtitle-only mode) instead of crashing.
"""
import asyncio
import hashlib
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
AUDIO = ROOT / "audio"


def cache_name(text, voice, rate, pitch="+0Hz", volume="+0%"):
    raw = f"{voice}|{rate}|{pitch}|{volume}|{text}".encode("utf-8")
    return "dyn-" + hashlib.sha256(raw).hexdigest()[:16] + ".mp3"


async def _synth(text, voice, rate, out_path, pitch="+0Hz", volume="+0%"):
    import edge_tts  # imported lazily: stage works without it installed

    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume)
    await communicate.save(str(out_path))


def synthesize(text, voice="bn-BD-NabanitaNeural", rate="+0%", filename=None,
               pitch="+0Hz", volume="+0%"):
    """Return the audio filename (relative to audio/) or None on failure."""
    AUDIO.mkdir(exist_ok=True)
    name = filename or cache_name(text, voice, rate, pitch, volume)
    out = AUDIO / name
    if out.exists() and out.stat().st_size > 0:
        return name
    try:
        asyncio.run(_synth(text, voice, rate, out, pitch, volume))
    except Exception as exc:  # network, SSL, missing package, endpoint change
        print(f"TTS failed ({exc.__class__.__name__}: {exc}); subtitle-only")
        if out.exists() and out.stat().st_size == 0:
            out.unlink()
        return None
    return name if out.exists() and out.stat().st_size > 0 else None
