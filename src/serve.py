#!/usr/bin/env python3
"""Avatar stage + controller server. Standard library only, no GPU.

Usage: python src/serve.py [port]        (default 8765)
  Stage (OBS Browser Source 1280x720):  http://127.0.0.1:8765/
  Controller (human operator):          http://127.0.0.1:8765/control

Pipeline (idea from LiveTalking, see docs/IDEAS-FROM.md):
  script loop / FAQ answer / operator message
      -> priority queue (interrupt > FAQ > normal > script loop)
      -> Edge TTS audio (cached) or subtitle-only fallback
      -> stage plays it, avatar mouth follows audio amplitude
Product rotation + price/offer card + WhatsApp CTA: gary-ai-live-avatar idea.
Controller panel + FAQ knowledge base: Fay / Linly-Talker idea.

Run ONE stage instance: /api/next hands each segment to whoever asks first.
Binds to 127.0.0.1 only; do not expose this port to the internet.
"""
import http.server
import json
import pathlib
import socketserver
import sys
import threading
import urllib.parse
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import core
import tts_cache

ROOT = pathlib.Path(__file__).resolve().parent.parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765


class StreamState:
    def __init__(self):
        self.lock = threading.Lock()
        self.queue = core.SegmentQueue()
        self.paused = False
        self.scene_override = None      # {"scene": str, "seq": int}
        self.gesture_override = None    # {"gesture": {...}, "seq": int}
        self.seq = 0
        self.now_playing = None
        self.reload()

    def reload(self):
        self.catalog = core.load_catalog()
        self.faq = core.load_faq()
        self.gestures = core.load_gestures()
        self.gesture_rotator = core.GestureRotator(self.gestures)
        self.voices = core.load_voices()
        self.kb = core.load_product_kb()
        self.rotator = core.ChunkRotator()
        self.product_index = 0
        self.segment_index = 0

    @property
    def product(self):
        products = self.catalog["products"]
        return products[self.product_index % len(products)]

    def card(self, product=None):
        p = product or self.product
        return {k: p.get(k, "") for k in
                ("id", "name", "price", "offer", "whatsapp",
                 "demo_media", "demo_caption", "prerendered_video")}

    def decorate(self, segment, kind, product=None):
        """Attach product card + audio (pre-generated, else on-demand TTS)."""
        seg = dict(segment)
        seg.setdefault("id", uuid.uuid4().hex[:8])
        seg["kind"] = kind
        seg["type"] = core.segment_type(seg) if kind != "message" else "message"
        seg["gesture"] = core.gesture_for(seg["type"], self.gestures,
                                          rotator=self.gesture_rotator)
        preset = core.voice_preset(seg["type"], self.voices)
        seg["voice_preset"] = preset
        seg["product"] = self.card(product)
        seg["stream_label"] = self.catalog["stream_label"]
        seg["duration_est"] = core.estimate_duration(seg.get("text", ""))
        audio_file = None
        pre = ROOT / "audio" / f"{seg['id']}.mp3"
        if pre.exists() and pre.stat().st_size > 0:
            audio_file = pre.name
        elif seg.get("text"):
            audio_file = tts_cache.synthesize(
                seg["text"], self.catalog["voice"],
                seg.get("rate", preset["rate"]),
                pitch=seg.get("pitch", preset["pitch"]),
                volume=seg.get("volume", preset["volume"]))
        seg["audio"] = f"/audio/{audio_file}" if audio_file else None
        return seg

    def next_segment(self):
        with self.lock:
            if self.paused:
                return {"paused": True}
            queued = self.queue.pop()
            if queued is not None:
                self.now_playing = queued
                return queued
            product = self.product
            if product.get("use_script_library"):
                # China-style chunk loop: hook->intro->demo->price->... with
                # rotating lines, then rotate to the next product.
                sequence = self.rotator.sequence()
                category = sequence[self.segment_index % len(sequence)]
                self.segment_index += 1
                if self.segment_index >= len(sequence):
                    self.segment_index = 0
                    self.product_index = ((self.product_index + 1)
                                          % len(self.catalog["products"]))
                seg = self.rotator.next_chunk(category, product)
                if seg is not None:
                    decorated = self.decorate(seg, "script", product)
                    self.now_playing = decorated
                    return decorated
            segments = product.get("segments", [])
            if not segments:  # product without script: rotate onward
                self.product_index = (self.product_index + 1) % len(self.catalog["products"])
                return {"paused": False, "wait": 2}
            seg = segments[self.segment_index % len(segments)]
            self.segment_index += 1
            if self.segment_index >= len(segments):
                self.segment_index = 0
                # gary-ai-live-avatar idea: rotate to next product each loop
                self.product_index = (self.product_index + 1) % len(self.catalog["products"])
            decorated = self.decorate(seg, "script", product)
            self.now_playing = decorated
            return decorated

    def enqueue(self, text, priority, scene="avatar", kind="message"):
        seg = self.decorate({"text": text, "scene": scene}, kind)
        self.queue.push(seg, priority)
        return seg

    def snapshot(self):
        with self.lock:
            return {
                "paused": self.paused,
                "seq": self.seq,
                "scene_override": self.scene_override,
                "stream_label": self.catalog["stream_label"],
                "product": self.card(),
                "products": [self.card(p) for p in self.catalog["products"]],
                "now_playing": self.now_playing,
                "queue": self.queue.peek_all(),
                "faq_count": len(self.faq),
                "kb_count": len(self.kb.get("products", [])),
                "gesture_count": len(self.gestures.get("gestures", [])),
                "gesture_categories": self.gestures.get("categories", {}),
                "gesture_override": self.gesture_override,
            }


STATE = StreamState()


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, fmt, *args):
        pass

    def send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return {}

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path in ("/", "/index.html"):
            self.path = "/web/index.html"
            return super().do_GET()
        if path in ("/control", "/control.html"):
            self.path = "/web/control.html"
            return super().do_GET()
        if path == "/api/state":
            return self.send_json(STATE.snapshot())
        if path == "/api/next":
            return self.send_json(STATE.next_segment())
        if path == "/api/gestures":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            def one(name, default=""):
                return qs.get(name, [default])[0]
            try:
                limit = int(one("limit", "60"))
                offset = int(one("offset", "0"))
            except ValueError:
                limit, offset = 60, 0
            return self.send_json(core.search_gestures(
                STATE.gestures, query=one("q"), category=one("category"),
                limit=limit, offset=offset))
        return super().do_GET()

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        data = self.read_json()
        if path == "/api/enqueue":
            text = (data.get("text") or "").strip()
            if not text:
                return self.send_json({"error": "text required"}, 400)
            priority = (core.PRIORITY_INTERRUPT if data.get("interrupt")
                        else core.PRIORITY_NORMAL)
            seg = STATE.enqueue(text, priority, data.get("scene", "avatar"))
            return self.send_json({"queued": seg, "queue_len": len(STATE.queue)})
        if path == "/api/faq":
            question = (data.get("question") or "").strip()
            # Product knowledge base first (13,000-product idea, scaled),
            # then the general FAQ list.
            hit = core.kb_search(question, STATE.kb,
                                 current_product_id=STATE.product.get("id"))
            if hit:
                seg = STATE.enqueue(hit["answer"], core.PRIORITY_FAQ,
                                    "faq", kind="faq")
                return self.send_json({"matched": True, "faq_id": hit["matched"],
                                       "source": "kb",
                                       "product_id": hit["product_id"],
                                       "score": hit["score"], "queued": seg})
            entry, score = core.faq_match(question, STATE.faq)
            if not entry:
                return self.send_json({"matched": False,
                                       "hint": "no FAQ match; answer manually "
                                               "or add it to config/faq.json"})
            seg = STATE.enqueue(entry["answer"], core.PRIORITY_FAQ,
                                entry.get("scene", "faq"), kind="faq")
            return self.send_json({"matched": True, "faq_id": entry["id"],
                                   "score": score, "queued": seg})
        if path == "/api/control":
            action = data.get("action")
            with STATE.lock:
                if action == "pause":
                    STATE.paused = True
                elif action == "resume":
                    STATE.paused = False
                elif action == "next_product":
                    STATE.product_index = ((STATE.product_index + 1)
                                           % len(STATE.catalog["products"]))
                    STATE.segment_index = 0
                elif action == "set_product":
                    ids = [p.get("id") for p in STATE.catalog["products"]]
                    if data.get("product_id") in ids:
                        STATE.product_index = ids.index(data["product_id"])
                        STATE.segment_index = 0
                elif action == "clear_queue":
                    STATE.queue.clear()
                elif action == "scene":
                    STATE.seq += 1
                    STATE.scene_override = {"scene": data.get("scene", "avatar"),
                                            "seq": STATE.seq}
                elif action == "gesture":
                    gid = data.get("gesture", "")
                    match = core.gesture_by_id(gid, STATE.gestures)
                    if not match:
                        return self.send_json(
                            {"error": f"unknown gesture {gid}"}, 400)
                    STATE.seq += 1
                    STATE.gesture_override = {"gesture": match,
                                              "seq": STATE.seq}
                elif action == "gesture_random":
                    match = STATE.gesture_rotator.random_gesture(
                        data.get("category") or None)
                    if not match:
                        return self.send_json(
                            {"error": "no gesture in that category"}, 400)
                    STATE.seq += 1
                    STATE.gesture_override = {"gesture": match,
                                              "seq": STATE.seq}
                elif action == "reload":
                    STATE.reload()
                else:
                    return self.send_json({"error": f"unknown action {action}"}, 400)
            return self.send_json(STATE.snapshot())
        return self.send_json({"error": "not found"}, 404)


if __name__ == "__main__":
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Handler) as httpd:
        print(f"Stage (OBS):  http://127.0.0.1:{PORT}/")
        print(f"Controller:   http://127.0.0.1:{PORT}/control")
        print("Ctrl+C to stop.")
        httpd.serve_forever()
