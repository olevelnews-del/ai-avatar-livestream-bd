#!/usr/bin/env python3
"""Tests for the 1,000+ gesture library and its generator.
Run: python -m unittest discover -s tests -v"""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import core
import generate_gestures


class GestureLibraryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = core.load_gestures()
        cls.gestures = cls.data["gestures"]
        cls.by_id = {g["id"]: g for g in cls.gestures}

    def test_at_least_1000_gestures(self):
        self.assertGreaterEqual(len(self.gestures), 1000)
        self.assertEqual(self.data["total"], len(self.gestures))

    def test_added_2000_more_round2(self):
        # round 1 total was 1,350; round 2 adds at least 2,000 more
        self.assertGreaterEqual(len(self.gestures), 1350 + 2000)
        self.assertGreaterEqual(len(generate_gestures.PRIMITIVES), 100)

    def test_new_primitives_from_research(self):
        for pid in ("unbox", "peel_seal", "tap_product", "finger_tap_table",
                    "apply_cream", "scan_qr", "count_money", "steeple",
                    "chop_point", "pinch_detail", "more_please", "all_done",
                    "dance_step", "laugh", "idle_look_around"):
            self.assertIn(f"{pid}_both_mid_normal_x1", self.by_id, pid) \
                if f"{pid}_both_mid_normal_x1" in self.by_id else \
                self.assertTrue(any(g["primitive"] == pid
                                    for g in self.gestures), pid)

    def test_face_tier(self):
        faces = [g for g in self.gestures if g.get("face")]
        self.assertGreaterEqual(len(faces), 700)
        smile = self.by_id["wave_face_smile"]
        surprised = self.by_id["wave_face_surprised"]
        self.assertNotEqual(smile["face"]["brow_deg"],
                            surprised["face"]["brow_deg"])
        self.assertNotEqual(smile["face"]["eye_scale"],
                            surprised["face"]["eye_scale"])

    def test_sequence_tier(self):
        seqs = [g for g in self.gestures if g.get("sequence")]
        self.assertEqual(len(seqs), 450)
        g = self.by_id["seq_unbox_then_thumbs_up"]
        self.assertEqual(g["sequence_of"], ["unbox", "thumbs_up"])
        self.assertEqual(len(g["sequence"]), 2)
        self.assertNotEqual(g["sequence"][0]["arm_l_deg"],
                            g["sequence"][1]["arm_l_deg"])
        self.assertEqual(self.data["categories"]["sequence"], 450)

    def test_unique_ids(self):
        ids = [g["id"] for g in self.gestures]
        self.assertEqual(len(ids), len(set(ids)))

    def test_handmade_48_preserved(self):
        handmade = [g for g in self.gestures if g.get("source") == "handmade"]
        self.assertEqual(len(handmade), 48)
        for gid in ("wave", "point_price", "point_down", "thank_you",
                    "hold_product_both", "cash_cod"):
            self.assertIn(gid, self.by_id)

    def test_schema_every_gesture_in_stage_range(self):
        self.assertEqual(generate_gestures.validate_gestures(self.data), [])
        for g in self.gestures:
            self.assertGreater(g["duration_ms"], 0)
            self.assertTrue(g["category"])
            self.assertEqual(len(g["arm_l_deg"]), 2)
            self.assertEqual(len(g["arm_r_deg"]), 2)

    def test_generated_names_systematic_and_searchable(self):
        # e.g. point_price_left_fast style: primitive_side_height_speed_xN
        self.assertIn("point_price_left_mid_fast_x3", self.by_id)
        self.assertIn("wave_right_high_slow_x2", self.by_id)
        g = self.by_id["point_price_left_mid_fast_x3"]
        self.assertEqual(g["primitive"], "point_price")
        self.assertEqual(g["side"], "left")
        self.assertEqual(g["speed"], "fast")
        self.assertEqual(g["repeat"], 3)

    def test_variants_actually_differ(self):
        # side/height/speed variants must change real parameters,
        # not just the name
        left = self.by_id["wave_left_mid_normal_x3"]
        right = self.by_id["wave_right_mid_normal_x3"]
        self.assertNotEqual(left["arm_l_deg"], right["arm_l_deg"])
        low = self.by_id["wave_right_low_normal_x3"]
        high = self.by_id["wave_right_high_normal_x3"]
        self.assertNotEqual(low["arm_r_deg"], high["arm_r_deg"])
        slow = self.by_id["wave_right_mid_slow_x2"]
        fast = self.by_id["wave_right_mid_fast_x4"]
        self.assertGreater(slow["duration_ms"], fast["duration_ms"])
        self.assertNotEqual(slow["repeat"], fast["repeat"])

    def test_categories_cover_selling_gestures(self):
        cats = self.data["categories"]
        for cat in ("greeting", "pointing", "presenting", "demo",
                    "counting", "emotion", "qa", "order", "closing"):
            self.assertGreater(cats[cat], 50, cat)
        self.assertEqual(sum(cats.values()), len(self.gestures))


class GeneratorTest(unittest.TestCase):
    def test_generator_deterministic(self):
        first = generate_gestures.build_gestures()
        second = generate_gestures.build_gestures()
        self.assertEqual(json.dumps(first, ensure_ascii=False, sort_keys=True),
                         json.dumps(second, ensure_ascii=False, sort_keys=True))

    def test_committed_file_matches_generator(self):
        built = generate_gestures.build_gestures()
        on_disk = json.loads(
            (ROOT / "config" / "gestures.json").read_text(encoding="utf-8"))
        self.assertEqual(built, on_disk)


class GesturePoolTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = core.load_gestures()
        cls.ids = {g["id"] for g in cls.data["gestures"]}

    def test_pools_valid_ids_and_sized(self):
        pools = self.data["segment_type_pools"]
        for seg_type in ("hook", "intro", "demo", "price", "trust", "qa",
                         "faq", "cta", "order", "urgency", "transition",
                         "closing", "message", "script"):
            pool = pools[seg_type]
            self.assertGreaterEqual(len(pool), 20, seg_type)
            self.assertTrue(all(gid in self.ids for gid in pool), seg_type)
            # canonical hand-made gesture leads each pool
            self.assertEqual(pool[0],
                             self.data["segment_type_map"][seg_type])
            # sequences rotate in too
            self.assertTrue(any(gid.startswith("seq_") for gid in pool),
                            seg_type)

    def test_rotator_varies_and_never_repeats_back_to_back(self):
        rot = core.GestureRotator(self.data, seed=42)
        picks = [rot.next("price")["id"] for _ in range(40)]
        self.assertGreater(len(set(picks)), 10)  # real variety
        for a, b in zip(picks, picks[1:]):
            self.assertNotEqual(a, b)
        pool = set(self.data["segment_type_pools"]["price"])
        self.assertTrue(all(p in pool for p in picks))

    def test_canonical_mapping_without_rotator(self):
        self.assertEqual(core.gesture_for("hook", self.data)["id"], "wave")
        self.assertEqual(core.gesture_for("price", self.data)["id"],
                         "point_price")

    def test_random_gesture_by_category(self):
        rot = core.GestureRotator(self.data, seed=7)
        for _ in range(20):
            self.assertEqual(rot.random_gesture("demo")["category"], "demo")
        self.assertIsNone(rot.random_gesture("no-such-category"))


class GestureSearchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = core.load_gestures()

    def test_search_and_pagination(self):
        page1 = core.search_gestures(self.data, limit=60, offset=0)
        page2 = core.search_gestures(self.data, limit=60, offset=60)
        self.assertEqual(page1["total"], len(self.data["gestures"]))
        self.assertEqual(len(page1["gestures"]), 60)
        ids1 = {g["id"] for g in page1["gestures"]}
        ids2 = {g["id"] for g in page2["gestures"]}
        self.assertFalse(ids1 & ids2)

    def test_search_by_name_and_category(self):
        hit = core.search_gestures(self.data, query="point_price_left")
        self.assertGreater(hit["total"], 0)
        self.assertTrue(all("point_price_left" in g["id"]
                            for g in hit["gestures"]))
        demo = core.search_gestures(self.data, category="demo", limit=120)
        self.assertEqual(demo["total"], self.data["categories"]["demo"])
        self.assertTrue(all(g["category"] == "demo"
                            for g in demo["gestures"]))


if __name__ == "__main__":
    unittest.main()
