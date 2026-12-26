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
import random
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
        if product.get("use_script_library"):
            out.extend(library_segments(product))
    for entry in faq_entries:
        out.append({"id": "faq-" + entry["id"], "scene": entry.get("scene", "faq"),
                    "text": entry["answer"], "product_id": ""})
    return out


# ---------------------------------------------------------------------------
# Collections added 2026-12-26 (the 4 China-style parts):
# 1 gesture library  2 voice presets  3 script chunk library  4 product KB
# ---------------------------------------------------------------------------

def load_gestures():
    data = load_json("gestures.json", {"gestures": [], "segment_type_map": {}})
    return data


_FALLBACK_GESTURE = {"id": "talk_open", "label_bn": "talk_open",
                     "duration_ms": 1600, "repeat": 1,
                     "arm_l_deg": [-30, -55], "arm_r_deg": [-55, -30],
                     "head_tilt_deg": 0, "bounce_px": 2, "lean_deg": 0}


def gesture_by_id(gesture_id, gesture_data=None):
    data = gesture_data if gesture_data is not None else load_gestures()
    for g in data.get("gestures", []):
        if g["id"] == gesture_id:
            return g
    return None


class GestureRotator:
    """Picks auto-play gestures from each segment type's pool
    (config/gestures.json segment_type_pools) so the stream rotates
    through related gestures instead of repeating one fixed pose.
    Seeded RNG, never repeats the same gesture twice in a row per type."""

    def __init__(self, gesture_data=None, seed=20261226):
        self.data = gesture_data if gesture_data is not None else load_gestures()
        self._by_id = {g["id"]: g for g in self.data.get("gestures", [])}
        self._rng = random.Random(seed)
        self._last = {}   # segment_type -> last gesture id
        self._lock = threading.Lock()

    def next(self, segment_type):
        pool = [gid for gid in
                self.data.get("segment_type_pools", {}).get(segment_type, [])
                if gid in self._by_id]
        if not pool:
            return gesture_for(segment_type, self.data)
        with self._lock:
            choices = [gid for gid in pool
                       if gid != self._last.get(segment_type)] or pool
            gid = self._rng.choice(choices)
            self._last[segment_type] = gid
        return self._by_id[gid]

    def random_gesture(self, category=None):
        """Any gesture from the library (controller random button)."""
        gestures = [g for g in self.data.get("gestures", [])
                    if not category or g.get("category") == category]
        if not gestures:
            return None
        with self._lock:
            return self._rng.choice(gestures)


def gesture_for(segment_type, gesture_data=None, rotator=None):
    """Gesture for a segment type. With a GestureRotator, rotates through
    the type's pool; without one, returns the canonical mapped gesture
    (hook->wave, price->point_price, cta->point_down...)."""
    if rotator is not None:
        return rotator.next(segment_type)
    data = gesture_data if gesture_data is not None else load_gestures()
    gid = data.get("segment_type_map", {}).get(segment_type, "talk_open")
    return gesture_by_id(gid, data) or dict(_FALLBACK_GESTURE, id=gid,
                                            label_bn=gid)


def search_gestures(gesture_data, query="", category="", limit=60, offset=0):
    """Search/filter/page the gesture library for the controller.
    Query matches id, Bangla label, category and primitive."""
    q = (query or "").strip().lower()
    matches = []
    for g in gesture_data.get("gestures", []):
        if category and g.get("category") != category:
            continue
        if q and q not in " ".join(
                str(g.get(k, "")) for k in
                ("id", "label_bn", "category", "primitive")).lower():
            continue
        matches.append(g)
    limit = max(1, min(int(limit or 60), 120))
    offset = max(0, int(offset or 0))
    page = matches[offset:offset + limit]
    return {"total": len(matches), "offset": offset, "limit": limit,
            "gestures": [{"id": g["id"],
                          "label_bn": g.get("label_bn", g["id"]),
                          "category": g.get("category", "")}
                         for g in page]}


def load_voices():
    return load_json("voices.json", {"voices": [], "presets": {}})


def voice_preset(segment_type, voices_data=None):
    """Delivery preset (rate/pitch/volume) for a segment type."""
    data = voices_data if voices_data is not None else load_voices()
    presets = data.get("presets", {})
    return dict(presets.get(segment_type) or presets.get("script")
                or {"rate": "+0%", "pitch": "+0Hz", "volume": "+0%"})


_TYPE_HINTS = [
    ("hook", ("hook",)), ("intro", ("intro",)), ("demo", ("demo",)),
    ("price", ("price",)), ("trust", ("trust",)), ("qa", ("qa", "question")),
    ("cta", ("cta", "order")), ("urgency", ("urgency",)),
    ("transition", ("transition",)), ("closing", ("closing", "close")),
    ("faq", ("faq",)),
]


def segment_type(segment):
    """Classify a segment: explicit type > id hint > scene."""
    if segment.get("type"):
        return segment["type"]
    sid = (segment.get("id") or "").lower()
    for stype, hints in _TYPE_HINTS:
        if any(h in sid for h in hints):
            return stype
    scene = segment.get("scene", "avatar")
    return {"order": "cta", "demo": "demo", "faq": "faq"}.get(scene, "script")


def load_script_library():
    return load_json("script-library.json", {"sequence": [], "chunks": {}})


def fill_placeholders(text, product):
    values = {
        "product": product.get("name", "পণ্য"),
        "price": product.get("price", "দাম জানতে WhatsApp করুন"),
        "offer": product.get("offer", ""),
        "whatsapp": product.get("whatsapp", ""),
    }
    out = text or ""
    for key, val in values.items():
        out = out.replace("{" + key + "}", str(val))
    return re.sub(r"\s+", " ", out).strip()


class ChunkRotator:
    """Rotates script chunks per category without repeating a line until
    the whole category has played (deterministic, testable)."""

    def __init__(self, library=None):
        self.library = library if library is not None else load_script_library()
        self._next = {}   # category -> next index

    def categories(self):
        return list(self.library.get("chunks", {}).keys())

    def next_chunk(self, category, product):
        chunks = self.library.get("chunks", {}).get(category, [])
        if not chunks:
            return None
        idx = self._next.get(category, 0) % len(chunks)
        self._next[category] = idx + 1
        return {
            "id": f"lib-{product.get('id','p')}-{category}-{idx}",
            "type": category,
            "scene": {"demo": "demo", "cta": "order", "qa": "faq"}.get(category, "avatar"),
            "text": fill_placeholders(chunks[idx], product),
            "product_id": product.get("id", ""),
        }

    def sequence(self):
        return self.library.get("sequence") or self.categories()


def library_segments(product, library=None):
    """Every library chunk filled for one product (for voice pre-generation)."""
    lib = library if library is not None else load_script_library()
    out = []
    for category, chunks in lib.get("chunks", {}).items():
        for idx, text in enumerate(chunks):
            out.append({
                "id": f"lib-{product.get('id','p')}-{category}-{idx}",
                "type": category,
                "scene": {"demo": "demo", "cta": "order", "qa": "faq"}.get(category, "avatar"),
                "text": fill_placeholders(text, product),
                "product_id": product.get("id", ""),
            })
    return out


def load_product_kb():
    """config/product-kb.json if the operator made one, else the example."""
    data = load_json("product-kb.json", None)
    if data and data.get("products"):
        return data
    return load_json("product-kb.example.json", {"products": []})


_GENERIC_QUESTIONS = [
    ("price", ("দাম", "price", "কত টাকা", "dam koto", "price koto", "কত")),
    ("delivery", ("ডেলিভারি", "delivery", "পৌঁছাবে", "কতদিনে পাবো")),
    ("cod", ("ক্যাশ অন", "cod", "cash on", "টাকা কখন", "অগ্রিম")),
    ("order", ("order", "অর্ডার", "কিনবো", "কিনতে", "kinbo")),
    ("sizes", ("সাইজ", "size", "আকার", "কয়টা সাইজ")),
]


def kb_search(question, kb=None, current_product_id=None):
    """Search the product knowledge base for a comment answer.

    Order: per-product FAQ entries, then generic field answers
    (price/delivery/COD/order/sizes) for the best-matching product.
    The currently-shown product wins ties. Returns dict or None.
    Scales to thousands of products: keyword scoring, no embeddings.
    """
    data = kb if kb is not None else load_product_kb()
    products = data.get("products", [])
    if not products:
        return None
    q = " " + normalize(question) + " "

    def kw_score(keywords):
        score = 0
        for kw in keywords or []:
            nkw = normalize(kw)
            if nkw and nkw in q:
                score += 2 if " " in nkw else 1
        return score

    # 1) per-product FAQ
    best = None
    for product in products:
        pscore = kw_score(product.get("keywords"))
        if product.get("id") == current_product_id:
            pscore += 1
        for entry in product.get("faq", []):
            score = kw_score(entry.get("keywords"))
            if score > 0:
                total = score * 10 + pscore
                if best is None or total > best[0]:
                    best = (total, {"answer": entry["answer"],
                                    "product_id": product.get("id", ""),
                                    "matched": "faq:" + entry.get("id", ""),
                                    "score": total, "source": "kb"})
    if best:
        return best[1]

    # 2) generic field question about a product
    field = None
    for name, hints in _GENERIC_QUESTIONS:
        if kw_score(hints) > 0:
            field = name
            break
    if not field:
        return None
    scored = []
    for product in products:
        score = kw_score(product.get("keywords"))
        # product-name mention beats a shared keyword (টব vs কোকোপিট কিট)
        name_tokens = [t for t in normalize(product.get("name", "")).split()
                       if t not in ("উদাহরণ", "example")]
        if name_tokens and all((" " + t + " ") in q or t in q
                               for t in name_tokens[:1]):
            score += 3
        if product.get("id") == current_product_id:
            score += 1
        scored.append((score, product))
    scored.sort(key=lambda t: -t[0])
    if not scored or scored[0][0] == 0:
        return None
    product = scored[0][1]
    name = product.get("name", "পণ্য")
    wa = product.get("whatsapp", "")
    answers = {
        "price": f"{name}-এর দাম {product.get('price','')}। {product.get('offer','')} বিস্তারিত WhatsApp করুন {wa} নম্বরে।",
        "delivery": f"{name}-এর ডেলিভারি: {product.get('delivery','WhatsApp-এ জানুন')}।",
        "cod": (f"হ্যাঁ, {name}-এ ক্যাশ অন ডেলিভারি আছে। পণ্য হাতে পেয়ে টাকা দিন।"
                if product.get("cod") else
                f"{name}-এর পেমেন্টের নিয়ম WhatsApp-এ জানুন {wa} নম্বরে।"),
        "order": f"{name} order করতে WhatsApp করুন {wa} নম্বরে। নাম, ঠিকানা আর মোবাইল নম্বর পাঠালেই হবে।",
        "sizes": f"{name}-এর সাইজ: {', '.join(product.get('sizes', [])) or 'WhatsApp-এ জানুন'}।",
    }
    return {"answer": re.sub(r"\s+", " ", answers[field]).strip(),
            "product_id": product.get("id", ""), "matched": "field:" + field,
            "score": scored[0][0], "source": "kb"}
