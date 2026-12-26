#!/usr/bin/env python3
"""Core logic: priority segment queue + FAQ matching + config loading.

Architecture ideas (no code copied, see docs/IDEAS-FROM.md):
- LiveTalking: modular pipeline, queued script segments, interrupt messages.
- Fay / Linly-Talker: script library + FAQ knowledge answers.
- gary-ai-live-avatar: product rotation with price/offer cards + order CTA.
Pure standard library so it runs on a Core i3 / 16GB PC with no GPU.
"""
import heapq
import itertools
import json
import pathlib
import re
import threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"

# Priorities: higher plays sooner. Script loop is the implicit 0.
PRIORITY_SCRIPT = 0
PRIORITY_NORMAL = 10
PRIORITY_FAQ = 50
PRIORITY_INTERRUPT = 100


class SegmentQueue:
    """Thread-safe priority queue of segments waiting to be spoken."""

    def __init__(self):
        self._heap = []
        self._counter = itertools.count()
        self._lock = threading.Lock()

    def push(self, segment, priority=PRIORITY_NORMAL):
        item = dict(segment)
        item["priority"] = priority
        with self._lock:
            # heapq is min-heap: negate priority, counter keeps FIFO within it
            heapq.heappush(self._heap, (-priority, next(self._counter), item))
        return item

    def pop(self):
        with self._lock:
            if not self._heap:
                return None
            return heapq.heappop(self._heap)[2]

    def peek_all(self):
        with self._lock:
            return [item for _, _, item in sorted(self._heap)]

    def clear(self):
        with self._lock:
            n = len(self._heap)
            self._heap = []
            return n

    def __len__(self):
        with self._lock:
            return len(self._heap)


def normalize(text):
    """Lowercase, drop punctuation, collapse spaces. Works for Bangla,
    English and Banglish keywords alike."""
    text = (text or "").lower()
    text = re.sub(r"[^\w\s\u0980-\u09FF]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def faq_match(question, faq_entries):
    """Return (entry, score) for the best keyword match, or (None, 0).

    Score = number of the entry's keywords found in the question.
    Longer keyword phrases count double so specific rules win.
    """
    q = " " + normalize(question) + " "
    best, best_score = None, 0
    for entry in faq_entries:
        score = 0
        for kw in entry.get("keywords", []):
            nkw = normalize(kw)
            if nkw and nkw in q:
                score += 2 if " " in nkw else 1
        if score > best_score:
            best, best_score = entry, score
    return (best, best_score) if best_score > 0 else (None, 0)


def estimate_duration(text, chars_per_second=13):
    """Subtitle-only fallback timing when no TTS audio is available."""
    return max(3.0, len(text or "") / chars_per_second)


def load_json(name, default):
    path = CONFIG / name
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def load_catalog():
    """Products with their script segments.

    Preferred: config/products.json  {"voice":..., "products":[{...,"segments":[...]}]}
    Legacy fallback: config/product.json + config/script.json (single product).
    """
    data = load_json("products.json", None)
    if data and data.get("products"):
        return {
            "voice": data.get("voice", "bn-BD-NabanitaNeural"),
            "rate": data.get("rate", "+0%"),
            "stream_label": data.get("stream_label", "AI Avatar"),
            "products": data["products"],
        }
    product = load_json("product.json", {"name": "পণ্য", "price": "", "offer": "",
                                         "whatsapp": "", "demo_media": ""})
    script = load_json("script.json", {"segments": []})
    product = dict(product, id="product-1", segments=script.get("segments", []))
    return {
        "voice": script.get("voice", "bn-BD-NabanitaNeural"),
        "rate": script.get("rate", "+0%"),
        "stream_label": "AI Avatar",
        "products": [product],
    }


def load_faq():
    data = load_json("faq.json", {"faq": []})
    return data.get("faq", [])


def all_segments(catalog, faq_entries):
    """Every segment that needs a voice file: product scripts + FAQ answers."""
    out = []
    for product in catalog["products"]:
        for seg in product.get("segments", []):
            out.append(dict(seg, product_id=product.get("id", "")))
    for entry in faq_entries:
        out.append({"id": "faq-" + entry["id"], "scene": entry.get("scene", "faq"),
                    "text": entry["answer"], "product_id": ""})
    return out
