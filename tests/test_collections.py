#!/usr/bin/env python3
"""Tests for the 4 collections: gestures, voices, script library, KB.
Run: python -m unittest discover -s tests -v"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import core
import import_products


class GestureTest(unittest.TestCase):
    def test_library_size_and_unique_ids(self):
        gestures = core.load_gestures()["gestures"]
        self.assertGreaterEqual(len(gestures), 40)
        ids = [g["id"] for g in gestures]
        self.assertEqual(len(ids), len(set(ids)))
        for g in gestures:
            self.assertIn("arm_l_deg", g)
            self.assertIn("duration_ms", g)

    def test_segment_type_mapping(self):
        self.assertEqual(core.gesture_for("hook")["id"], "wave")
        self.assertEqual(core.gesture_for("price")["id"], "point_price")
        self.assertEqual(core.gesture_for("cta")["id"], "point_down")
        self.assertEqual(core.gesture_for("faq")["id"], "answer_point")

    def test_segment_type_inference(self):
        self.assertEqual(core.segment_type({"id": "coco-hook"}), "hook")
        self.assertEqual(core.segment_type({"id": "x", "scene": "order"}), "cta")
        self.assertEqual(core.segment_type({"id": "x", "type": "trust"}), "trust")


class VoiceTest(unittest.TestCase):
    def test_bangla_voices_present(self):
        ids = [v["id"] for v in core.load_voices()["voices"]]
        self.assertIn("bn-BD-NabanitaNeural", ids)
        self.assertIn("bn-BD-PradeepNeural", ids)

    def test_presets_differ_by_type(self):
        hook = core.voice_preset("hook")
        price = core.voice_preset("price")
        cta = core.voice_preset("cta")
        self.assertEqual(hook["rate"], "+8%")
        self.assertEqual(price["rate"], "-6%")
        self.assertEqual(cta["pitch"], "+6Hz")
        self.assertIn("rate", core.voice_preset("unknown-type"))


class ScriptLibraryTest(unittest.TestCase):
    def setUp(self):
        self.lib = core.load_script_library()
        self.product = {"id": "p1", "name": "কোকোপিট", "price": "১০০ টাকা",
                        "offer": "COD আছে", "whatsapp": "01XXXXXXXXX"}

    def test_library_counts(self):
        chunks = self.lib["chunks"]
        self.assertGreaterEqual(len(chunks["hook"]), 15)
        self.assertGreaterEqual(len(chunks["intro"]), 10)
        self.assertGreaterEqual(len(chunks["price"]), 10)
        self.assertGreaterEqual(len(chunks["cta"]), 15)
        self.assertGreaterEqual(sum(len(v) for v in chunks.values()), 100)

    def test_rotation_no_repeat_until_exhausted(self):
        rot = core.ChunkRotator(self.lib)
        n = len(self.lib["chunks"]["hook"])
        texts = [rot.next_chunk("hook", self.product)["text"] for _ in range(n)]
        self.assertEqual(len(set(texts)), n)
        again = rot.next_chunk("hook", self.product)["text"]
        self.assertEqual(again, texts[0])  # wraps only after full cycle

    def test_placeholders_filled(self):
        rot = core.ChunkRotator(self.lib)
        seg = rot.next_chunk("price", self.product)
        self.assertNotIn("{", seg["text"])
        self.assertEqual(seg["type"], "price")
        cta = core.fill_placeholders("WhatsApp {whatsapp} {product}", self.product)
        self.assertEqual(cta, "WhatsApp 01XXXXXXXXX কোকোপিট")

    def test_library_segments_unique_ids(self):
        segs = core.library_segments(self.product, self.lib)
        ids = [s["id"] for s in segs]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(segs), 100)


class KbTest(unittest.TestCase):
    def setUp(self):
        self.kb = core.load_product_kb()

    def test_kb_has_cocopeat_and_examples_marked(self):
        by_id = {p["id"]: p for p in self.kb["products"]}
        self.assertIn("cocopeat-kit", by_id)
        self.assertFalse(by_id["cocopeat-kit"]["example"])
        self.assertTrue(by_id["example-seeds"]["example"])

    def test_kb_product_faq_match(self):
        hit = core.kb_search("কোকোপিটে সার লাগে?", self.kb)
        self.assertEqual(hit["product_id"], "cocopeat-kit")
        self.assertTrue(hit["matched"].startswith("faq:"))

    def test_kb_generic_price_and_cod(self):
        hit = core.kb_search("কোকোপিটের দাম কত?", self.kb,
                             current_product_id="cocopeat-kit")
        self.assertEqual(hit["matched"], "field:price")
        hit = core.kb_search("cocopeat cod ache?", self.kb)
        self.assertEqual(hit["matched"], "field:cod")

    def test_kb_no_match(self):
        self.assertIsNone(core.kb_search("আজ আবহাওয়া কেমন", self.kb))


class CsvImportTest(unittest.TestCase):
    def test_sample_csv_import(self):
        text = (pathlib.Path(__file__).resolve().parent.parent
                / "config" / "products.sample.csv").read_text(encoding="utf-8")
        kb = import_products.parse_csv_text(text)
        self.assertEqual(len(kb["products"]), 3)
        coco = kb["products"][0]
        self.assertEqual(coco["id"], "cocopeat-kit")
        self.assertTrue(coco["cod"])
        self.assertIn("cocopeat", coco["keywords"])
        self.assertTrue(coco["faq"])
        # imported KB is searchable
        hit = core.kb_search("টবের দাম কত?", kb)
        self.assertEqual(hit["product_id"], "example-pot")

    def test_duplicate_ids_made_unique(self):
        kb = import_products.parse_csv_text(
            "id,name,price\nx,এক,১\nx,দুই,২\n")
        self.assertEqual([p["id"] for p in kb["products"]], ["x", "x-2"])


if __name__ == "__main__":
    unittest.main()
