#!/usr/bin/env python3
"""Run: python -m unittest discover -s tests -v"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import core


class QueueTest(unittest.TestCase):
    def test_priority_order_interrupt_faq_normal(self):
        q = core.SegmentQueue()
        q.push({"text": "normal"}, core.PRIORITY_NORMAL)
        q.push({"text": "faq"}, core.PRIORITY_FAQ)
        q.push({"text": "interrupt"}, core.PRIORITY_INTERRUPT)
        self.assertEqual([q.pop()["text"] for _ in range(3)],
                         ["interrupt", "faq", "normal"])

    def test_fifo_within_same_priority(self):
        q = core.SegmentQueue()
        q.push({"text": "first"}, core.PRIORITY_NORMAL)
        q.push({"text": "second"}, core.PRIORITY_NORMAL)
        self.assertEqual(q.pop()["text"], "first")
        self.assertEqual(q.pop()["text"], "second")
        self.assertIsNone(q.pop())


class FaqTest(unittest.TestCase):
    def setUp(self):
        self.faq = core.load_faq()

    def test_bangla_price_question(self):
        entry, score = core.faq_match("ভাই দাম কত?", self.faq)
        self.assertEqual(entry["id"], "price")
        self.assertGreater(score, 0)

    def test_banglish_delivery_question(self):
        entry, _ = core.faq_match("delivery ache? cod hobe?", self.faq)
        self.assertEqual(entry["id"], "delivery")

    def test_no_match_returns_none(self):
        entry, score = core.faq_match("আজ আবহাওয়া কেমন", self.faq)
        self.assertIsNone(entry)
        self.assertEqual(score, 0)


class CatalogTest(unittest.TestCase):
    def test_products_have_segments_and_rotation(self):
        catalog = core.load_catalog()
        self.assertGreaterEqual(len(catalog["products"]), 2)
        for product in catalog["products"]:
            self.assertTrue(product["segments"], product["id"])
            self.assertIn("whatsapp", product)

    def test_all_segments_include_faq_answers(self):
        catalog = core.load_catalog()
        segments = core.all_segments(catalog, core.load_faq())
        ids = [s["id"] for s in segments]
        self.assertIn("faq-price", ids)
        self.assertEqual(len(ids), len(set(ids)), "segment ids must be unique")

    def test_duration_estimate(self):
        self.assertGreaterEqual(core.estimate_duration("ছোট"), 3.0)
        self.assertGreater(core.estimate_duration("ক" * 260), 10)


if __name__ == "__main__":
    unittest.main()
