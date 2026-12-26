#!/usr/bin/env python3
"""Deterministically build config/gestures.json (4,938 gestures).

How the library is composed (see docs/GESTURES.md):
  48 hand-made gestures (config/gestures.handmade.json, kept as-is)
+ generated variants of 120 gesture primitives, crossed with
    side   : left / right / both   (which arm leads, real angle changes)
    height : low / mid / high      (arm raised less / normal / more)
    speed  : slow / normal / fast  (duration + repeat count change)
  = 120 x 3 x 3 x 3 = 3,240 variants
+ head-expression variants (tilt left/right, nod, lively) = 120 x 4 = 480
+ face-expression variants (smile/joyful/surprised/serious/relaxed/
  confident brow/eye/mouth) = 120 x 6 = 720
+ two-step sequences (30 firsts x 15 seconds) = 450
  Total 48 + 3,240 + 480 + 720 + 450 = 4,938 gestures.
  (Round 1 was 1,350; round 2 added 78 researched primitives + face
  and sequence tiers = +3,588. Sources: docs/GESTURES.md.)

Honest note: Baidu's ~8,000 avatar gestures were motion-captured from a
human. Ours are parametric combinations, but every entry carries real
arm/head/body (and face/sequence where present) parameters inside the
stage's supported ranges, so every one actually animates on the stage.
None are fake/placeholder rows.

Usage:
  python src/generate_gestures.py           # rebuild config/gestures.json
  python src/generate_gestures.py --check   # validate + print counts only
Reproducible: no randomness, same input -> byte-identical output.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"
HANDMADE_FILE = CONFIG / "gestures.handmade.json"
OUTPUT_FILE = CONFIG / "gestures.json"

# Stage-supported parameter ranges (web/index.html playGesture).
RANGES = {
    "duration_ms": (500, 4000),
    "repeat": (0, 6),
    "head_tilt_deg": (-12, 12),
    "bounce_px": (0, 10),
    "lean_deg": (-10, 10),
    "arm_deg": (-180, 0),
    "brow_deg": (-25, 25),
    "eye_scale": (0.6, 1.6),
    "mouth_w": (8, 26),
}

REST_ARM = [-10, -12]  # passive arm hanging at the side

# ---------------------------------------------------------------------------
# Gesture primitives. Each one is a real selling gesture; the generator
# crosses it with side/height/speed/expression to make the variants.
#   active : [from_deg, to_deg] swing of the leading arm(s)
#   mode   : single    = one arm does it, other rests (both = both arms)
#            both      = two-arm gesture, side = which arm leads higher
#            alternate = two-arm, arms move in opposite phase
#   pools  : segment types this primitive is suitable for (auto-play pool)
# ---------------------------------------------------------------------------
# id, category, label_bn, active, mode, duration_ms, repeat, head, bounce,
# lean, pools
PRIMITIVES = [
    # greeting
    ("wave", "greeting", "হাত নাড়া", [-150, -115], "single", 1600, 3, 3, 3, 0,
     ["hook", "transition"]),
    ("welcome_bow", "greeting", "স্বাগত ঝোঁক", [-20, -38], "both", 1800, 1, 6, 0, 7,
     ["hook", "intro", "closing"]),
    ("salute", "greeting", "সম্মান জানানো", [-138, -148], "single", 1500, 1, 0, 1, 0,
     ["hook", "trust"]),
    ("open_welcome", "greeting", "দুই হাত খুলে স্বাগত", [-75, -105], "both", 2000, 2, 0, 3, 0,
     ["hook", "intro"]),
    # pointing
    ("point_product", "pointing", "পণ্য দেখানো", [-78, -90], "single", 2000, 2, -3, 2, -3,
     ["intro", "demo", "price"]),
    ("point_price", "pointing", "দাম দেখানো", [-75, -88], "single", 2000, 2, 3, 2, 3,
     ["price"]),
    ("point_down", "pointing", "নিচে দেখানো", [-35, -58], "both", 1400, 3, 5, 3, 0,
     ["cta", "order"]),
    ("point_up", "pointing", "উপরে দেখানো", [-158, -172], "single", 1600, 2, -4, 2, 0,
     ["hook", "urgency", "trust"]),
    ("point_camera", "pointing", "দর্শককে দেখানো", [-55, -68], "both", 1600, 2, 0, 2, 0,
     ["hook", "urgency", "cta"]),
    ("point_side", "pointing", "পাশে দেখানো", [-88, -96], "single", 1800, 2, 0, 2, 0,
     ["intro", "demo", "transition"]),
    # presenting / explaining
    ("present_open", "presenting", "উপস্থাপন", [-70, -98], "both", 2200, 1, 0, 3, 0,
     ["intro", "demo"]),
    ("explain", "presenting", "বোঝানো", [-45, -78], "alternate", 1800, 2, 2, 2, 0,
     ["script", "message", "qa", "faq"]),
    ("talk", "presenting", "কথা বলা", [-32, -58], "alternate", 1600, 2, 2, 2, 0,
     ["message", "script"]),
    ("shrug", "presenting", "কাঁধ ঝাঁকানো", [-65, -85], "both", 1600, 2, -4, 3, 0,
     ["qa", "faq", "message"]),
    # product demo
    ("hold_product", "demo", "পণ্য ধরা", [-62, -72], "both", 2600, 1, 0, 2, 0,
     ["demo", "intro"]),
    ("show_size", "demo", "আকার দেখানো", [-70, -105], "both", 2000, 1, 0, 2, 0,
     ["demo", "price"]),
    ("weigh", "demo", "ওজন তুলনা", [-68, -48], "alternate", 2000, 2, 3, 2, 0,
     ["demo", "price", "trust"]),
    ("pour", "demo", "ঢালা", [-88, -118], "single", 2200, 2, 4, 1, 3,
     ["demo"]),
    ("mix", "demo", "মেশানো", [-58, -88], "alternate", 2000, 3, 3, 2, 0,
     ["demo"]),
    ("water", "demo", "পানি দেওয়া", [-68, -98], "single", 2200, 2, 4, 1, -3,
     ["demo"]),
    ("rotate_product", "demo", "পণ্য ঘোরানো", [-66, -108], "alternate", 2400, 2, 2, 2, 0,
     ["demo", "intro"]),
    # counting (offer points: ১, ২, ৩...)
    ("count_one", "counting", "এক গণনা", [-118, -126], "single", 1200, 1, 0, 2, 0,
     ["price", "trust", "script"]),
    ("count_two", "counting", "দুই গণনা", [-124, -132], "single", 1200, 1, 0, 2, 0,
     ["price", "trust", "script"]),
    ("count_three", "counting", "তিন গণনা", [-130, -138], "single", 1200, 1, 0, 2, 0,
     ["price", "trust", "script"]),
    # emotion / approval
    ("thumbs_up", "emotion", "থাম্বস আপ", [-94, -106], "single", 1500, 2, -3, 4, 0,
     ["trust", "closing", "cta"]),
    ("clap", "emotion", "তালি", [-62, -34], "both", 1500, 4, 0, 5, 0,
     ["hook", "celebrate", "closing"]),
    ("celebrate", "emotion", "উদযাপন", [-162, -140], "both", 1800, 2, 0, 8, 0,
     ["hook", "urgency", "closing"]),
    ("heart", "emotion", "ভালোবাসা", [-96, -78], "both", 2000, 1, 3, 3, 0,
     ["closing", "trust"]),
    ("surprise", "emotion", "অবাক", [-118, -142], "both", 1300, 1, -5, 6, 0,
     ["hook", "price", "urgency"]),
    # question / answer
    ("question", "qa", "প্রশ্ন", [-80, -96], "single", 1800, 2, -6, 2, 0,
     ["qa", "faq"]),
    ("answer", "qa", "উত্তর দেওয়া", [-84, -96], "single", 1800, 2, 2, 2, 0,
     ["qa", "faq"]),
    ("think", "qa", "ভাবা", [-114, -126], "single", 2200, 1, 6, 0, 2,
     ["qa", "faq", "script"]),
    ("listen", "qa", "শোনা", [-128, -138], "single", 2200, 1, 8, 0, 3,
     ["qa", "faq", "message"]),
    ("nod", "qa", "মাথা নেড়ে হ্যাঁ", [-12, -16], "both", 1400, 3, 7, 1, 4,
     ["trust", "qa", "faq", "closing"]),
    # order / call to action
    ("phone", "order", "WhatsApp ইশারা", [-138, -150], "single", 1800, 2, 6, 2, 0,
     ["cta", "order"]),
    ("write_order", "order", "order লেখা", [-68, -92], "alternate", 2000, 2, 6, 1, 4,
     ["cta", "order"]),
    ("delivery", "order", "ডেলিভারি ইশারা", [-80, -102], "alternate", 2000, 2, -2, 3, -2,
     ["cta", "order", "trust"]),
    ("cash_cod", "order", "ক্যাশ অন ডেলিভারি", [-64, -82], "both", 1800, 2, 2, 3, 0,
     ["cta", "order", "trust", "price"]),
    ("come_closer", "order", "কাছে ডাকা", [-72, -44], "both", 1600, 3, 3, 3, 2,
     ["hook", "cta", "urgency"]),
    ("stop_wait", "order", "অপেক্ষা করুন", [-90, -96], "both", 1600, 1, 0, 1, 0,
     ["urgency", "price", "hook"]),
    # closing
    ("goodbye", "closing", "বিদায়", [-146, -114], "single", 1800, 3, 3, 2, 0,
     ["closing", "transition"]),
    ("thank_you", "closing", "ধন্যবাদ", [-46, -58], "both", 2000, 1, 6, 1, 6,
     ["closing", "trust"]),
    # --- added Dec 26 round 2: ideas researched online (docs/GESTURES.md
    # "Sources consulted"): Baidu/Luo finger-tap + posture shifts, TikTok
    # LIVE demo actions (unbox, peel, tap, apply, point to anchor), Mixamo
    # / Rocketbox animation names, Live2D motion groups, presenter-gesture
    # manuals, sign-inspired clear gestures. Ideas/names only; poses ours.
    # product demo actions
    ("unbox", "demo", "বাক্স খোলা", [-52, -86], "both", 2200, 2, 5, 2, 4,
     ["demo", "intro", "hook"]),
    ("open_lid", "demo", "ঢাকনা খোলা", [-66, -104], "single", 1800, 2, 4, 2, 2,
     ["demo"]),
    ("peel_seal", "demo", "সিল খোলা", [-74, -112], "alternate", 2000, 2, 5, 1, 3,
     ["demo", "hook"]),
    ("tap_product", "demo", "পণ্যে টোকা", [-82, -94], "single", 1200, 4, 3, 2, 0,
     ["demo", "hook", "price"]),
    ("finger_tap_table", "presenting", "টেবিলে আঙুল টোকা", [-38, -50], "alternate", 1400, 4, 2, 1, 2,
     ["script", "message", "qa"]),
    ("smell", "demo", "গন্ধ শোঁকা", [-116, -128], "single", 2000, 2, 7, 1, 3,
     ["demo", "trust"]),
    ("apply_cream", "demo", "ক্রিম লাগানো", [-58, -84], "alternate", 2200, 3, 4, 1, 0,
     ["demo"]),
    ("spray", "demo", "স্প্রে করা", [-92, -108], "single", 1600, 3, 2, 2, -2,
     ["demo", "hook"]),
    ("wipe_clean", "demo", "মুছে পরিষ্কার", [-56, -92], "alternate", 2000, 3, 5, 2, 0,
     ["demo", "trust"]),
    ("measure_tape", "demo", "মাপ দেখানো", [-72, -118], "both", 2200, 1, 2, 1, 0,
     ["demo", "price"]),
    ("pack_box", "order", "বাক্সে প্যাক", [-48, -76], "both", 2000, 2, 6, 2, 5,
     ["order", "cta", "trust"]),
    ("tape_box", "order", "টেপ লাগানো", [-64, -96], "alternate", 1800, 3, 6, 1, 4,
     ["order", "trust"]),
    ("squeeze_soft", "demo", "নরম টিপে দেখানো", [-70, -88], "both", 1800, 3, 3, 3, 0,
     ["demo"]),
    ("stretch_flex", "demo", "টেনে দেখানো", [-84, -126], "both", 2000, 2, 0, 3, 0,
     ["demo", "trust"]),
    ("fold_cloth", "demo", "ভাঁজ করা", [-50, -82], "alternate", 2200, 2, 6, 1, 4,
     ["demo"]),
    ("hang_show", "demo", "ঝুলিয়ে দেখানো", [-128, -142], "single", 2200, 1, -3, 2, 0,
     ["demo", "intro"]),
    ("wear_show", "demo", "পরে দেখানো", [-104, -136], "both", 2200, 2, 0, 4, 0,
     ["demo", "intro"]),
    ("plant_seed", "demo", "বীজ বোনা", [-42, -66], "single", 2000, 3, 7, 1, 6,
     ["demo"]),
    ("garden_water", "demo", "গাছে পানি", [-76, -104], "single", 2400, 2, 5, 1, -4,
     ["demo"]),
    ("mix_soil", "demo", "মাটি মেশানো", [-46, -80], "alternate", 2200, 3, 6, 2, 5,
     ["demo"]),
    ("cook_stir", "demo", "রান্না নাড়া", [-62, -96], "single", 2200, 3, 5, 2, 3,
     ["demo"]),
    ("pour_tea", "demo", "চা ঢালা", [-86, -122], "single", 2400, 1, 4, 1, 4,
     ["demo", "closing"]),
    ("cut_open", "demo", "কেটে খোলা", [-78, -110], "alternate", 1800, 2, 5, 2, 3,
     ["demo", "hook"]),
    ("wash_hands", "demo", "হাত ধোয়া", [-54, -86], "alternate", 2000, 3, 4, 2, 2,
     ["demo", "trust"]),
    ("quality_check", "demo", "মান যাচাই", [-96, -116], "single", 2200, 2, 6, 1, 2,
     ["demo", "trust", "price"]),
    ("compare_two", "demo", "দুটো তুলনা", [-74, -58], "alternate", 2200, 2, 3, 2, 0,
     ["demo", "price", "qa"]),
    ("show_texture", "demo", "গঠন দেখানো", [-68, -92], "both", 2000, 2, 5, 1, 3,
     ["demo"]),
    ("close_to_camera", "demo", "ক্যামেরার কাছে আনা", [-88, -72], "both", 2000, 2, 0, 3, 0,
     ["demo", "hook", "intro"]),
    # order / phone / money
    ("hand_over", "order", "হাতে তুলে দেওয়া", [-66, -84], "both", 2000, 1, 3, 2, 3,
     ["order", "cta", "closing"]),
    ("receive_money", "order", "টাকা নেওয়া", [-58, -74], "single", 1800, 2, 5, 2, 3,
     ["order", "trust"]),
    ("count_money", "order", "টাকা গণনা", [-64, -90], "alternate", 2000, 3, 6, 1, 4,
     ["order", "price"]),
    ("scan_qr", "order", "QR স্ক্যান", [-84, -98], "single", 1800, 2, 6, 1, 2,
     ["order", "cta"]),
    ("show_phone", "order", "ফোন দেখানো", [-102, -114], "single", 2000, 1, 2, 2, 0,
     ["cta", "order", "demo"]),
    ("scroll_phone", "order", "ফোন স্ক্রল", [-92, -106], "single", 1800, 3, 7, 1, 3,
     ["cta", "message"]),
    ("type_message", "order", "মেসেজ লেখা", [-56, -78], "alternate", 1800, 3, 7, 1, 4,
     ["cta", "order", "message"]),
    ("call_customer", "order", "কল করা", [-132, -144], "single", 2000, 2, 6, 2, 0,
     ["cta", "order"]),
    ("delivery_bike", "order", "ডেলিভারি বাইক", [-72, -88], "both", 1800, 3, -2, 4, -3,
     ["order", "cta", "trust"]),
    ("gift_give", "order", "উপহার দেওয়া", [-62, -80], "both", 2200, 1, 3, 3, 3,
     ["order", "closing", "hook"]),
    ("knock_door", "order", "দরজায় টোকা", [-98, -118], "single", 1500, 3, 2, 2, 0,
     ["order", "hook"]),
    # emotion / lifestyle (Mixamo/Rocketbox names, sign-inspired)
    ("taste_yum", "emotion", "স্বাদে মজা", [-110, -124], "single", 1800, 2, 4, 4, 0,
     ["demo", "trust", "closing"]),
    ("eat_bite", "emotion", "খাওয়া", [-112, -126], "single", 1600, 3, 5, 2, 2,
     ["demo"]),
    ("drink_sip", "emotion", "চুমুক দেওয়া", [-118, -134], "single", 2000, 2, 6, 1, 3,
     ["demo", "closing"]),
    ("sleep_pose", "emotion", "ঘুমের ভঙ্গি", [-124, -132], "both", 2400, 1, 9, 0, 6,
     ["demo", "closing"]),
    ("exercise", "emotion", "ব্যায়াম", [-140, -96], "alternate", 1800, 3, 0, 7, 0,
     ["demo", "hook"]),
    ("sing", "emotion", "গান গাওয়া", [-96, -128], "both", 2200, 2, -4, 5, 0,
     ["hook", "closing", "transition"]),
    ("dance_step", "emotion", "নাচের ধাপ", [-118, -84], "alternate", 1600, 3, 0, 8, 0,
     ["hook", "closing", "transition"]),
    ("laugh", "emotion", "হাসি", [-58, -84], "both", 1600, 3, -5, 6, 0,
     ["hook", "qa", "closing"]),
    ("yawn", "emotion", "হাই তোলা", [-122, -138], "single", 2400, 1, -6, 1, 0,
     ["transition", "message"]),
    ("award_win", "emotion", "পুরস্কার জয়", [-158, -146], "both", 2000, 2, -3, 7, 0,
     ["hook", "trust", "closing"]),
    ("shield_trust", "emotion", "আস্থার ঢাল", [-70, -82], "both", 2200, 1, 0, 2, 0,
     ["trust", "price"]),
    ("hand_on_heart", "emotion", "বুকে হাত", [-88, -98], "single", 2200, 1, 4, 1, 3,
     ["trust", "closing", "qa"]),
    ("yes_strong", "qa", "জোরে হ্যাঁ", [-96, -112], "both", 1400, 3, 7, 4, 4,
     ["trust", "qa", "cta"]),
    ("no_soft", "qa", "নরম না", [-84, -100], "single", 1600, 3, -4, 1, 0,
     ["qa", "faq", "price"]),
    ("more_please", "order", "আরো চাই", [-72, -88], "both", 1600, 3, 3, 3, 2,
     ["cta", "order", "hook"]),
    ("all_done", "closing", "সব শেষ", [-96, -76], "both", 1800, 2, 2, 3, 0,
     ["closing", "transition"]),
    # presenter / explaining (manuals: steeple, chop, pinch, framing)
    ("steeple", "presenting", "আঙুলের চূড়া", [-78, -88], "both", 2400, 1, 2, 0, 2,
     ["qa", "trust", "script"]),
    ("chop_point", "presenting", "কেটে জোর দেওয়া", [-88, -64], "single", 1400, 3, 2, 3, 0,
     ["price", "urgency", "script"]),
    ("pinch_detail", "presenting", "ছোট্ট বিবরণ", [-104, -114], "single", 2000, 2, 4, 1, 0,
     ["demo", "qa", "price"]),
    ("framing_box", "presenting", "ফ্রেম দেখানো", [-82, -82], "both", 2200, 1, 0, 1, 0,
     ["intro", "demo", "script"]),
    ("open_palms_up", "presenting", "খোলা তালু", [-58, -76], "both", 2000, 2, 2, 3, 0,
     ["intro", "qa", "trust"]),
    ("palms_down_calm", "presenting", "শান্ত করুন", [-44, -58], "both", 2000, 2, 4, 1, 2,
     ["qa", "faq", "message"]),
    ("beat_flick", "presenting", "কথার তাল", [-76, -96], "alternate", 1400, 4, 2, 3, 0,
     ["script", "message", "hook"]),
    ("idea_bloom", "presenting", "ভাবনা ফোটা", [-66, -104], "both", 2000, 1, -4, 4, 0,
     ["hook", "intro", "qa"]),
    ("look_here", "pointing", "এদিকে দেখুন", [-98, -112], "both", 1600, 2, 0, 3, 0,
     ["hook", "demo", "urgency"]),
    ("listen_ear", "qa", "কানে শোনা", [-126, -136], "single", 2200, 1, 9, 0, 4,
     ["qa", "faq", "message"]),
    ("speak_mic", "presenting", "মাইকে বলা", [-108, -120], "single", 2000, 2, 3, 2, 0,
     ["hook", "message", "script"]),
    ("wait_palm", "order", "একটু অপেক্ষা", [-92, -98], "single", 2000, 1, 0, 1, 0,
     ["urgency", "price", "qa"]),
    ("beckon", "order", "হাতছানি ডাকা", [-78, -52], "single", 1600, 3, 3, 3, 2,
     ["hook", "cta", "urgency"]),
    ("go_there", "pointing", "ওদিকে যান", [-90, -102], "single", 1600, 2, 0, 2, -2,
     ["transition", "cta"]),
    ("big_small", "demo", "বড়-ছোট", [-120, -64], "both", 2200, 2, 2, 3, 0,
     ["demo", "price"]),
    ("heavy_light", "demo", "ভারী-হালকা", [-60, -96], "alternate", 2200, 2, 4, 2, 0,
     ["demo", "trust"]),
    ("fast_slow", "demo", "দ্রুত-ধীর", [-84, -118], "alternate", 1800, 3, 0, 4, 0,
     ["demo", "urgency"]),
    ("count_four", "counting", "চার গণনা", [-136, -144], "single", 1200, 1, 0, 2, 0,
     ["price", "trust", "script"]),
    ("count_five", "counting", "পাঁচ গণনা", [-142, -150], "single", 1200, 1, 0, 2, 0,
     ["price", "trust", "script"]),
    ("idle_look_around", "presenting", "চারদিকে তাকানো", [-16, -24], "both", 2600, 1, 6, 1, 3,
     ["transition", "message"]),
    ("scratch_head", "qa", "মাথা চুলকানো", [-130, -142], "single", 2000, 2, 7, 1, 3,
     ["qa", "faq"]),
    ("hands_on_hips", "presenting", "কোমরে হাত", [-38, -46], "both", 2200, 1, 0, 2, 0,
     ["hook", "trust", "script"]),
    ("arms_folded", "presenting", "হাত গোটানো", [-52, -60], "both", 2400, 1, 2, 0, 0,
     ["qa", "script", "trust"]),
]

# Category for each of the 48 hand-made gestures (for controller filter).
HANDMADE_CATEGORIES = {
    "idle": "presenting", "wave": "greeting", "wave_both": "greeting",
    "welcome_bow": "greeting", "point_product": "pointing",
    "point_price": "pointing", "point_down": "pointing",
    "point_up": "pointing", "point_camera": "pointing",
    "thumbs_up": "emotion", "thumbs_up_both": "emotion",
    "count_one": "counting", "count_two": "counting",
    "count_three": "counting", "hold_product_left": "demo",
    "hold_product_right": "demo", "hold_product_both": "demo",
    "present_open": "presenting", "explain_left": "presenting",
    "explain_right": "presenting", "explain_both": "presenting",
    "talk_open": "presenting", "nod_yes": "qa", "shake_no": "qa",
    "think": "qa", "surprise": "emotion", "happy_clap": "emotion",
    "celebrate": "emotion", "heart_hands": "emotion", "please": "order",
    "thank_you": "closing", "listen": "qa", "question": "qa",
    "answer_point": "qa", "show_size_small": "demo",
    "show_size_big": "demo", "weigh_hands": "demo", "pour_demo": "demo",
    "mix_demo": "demo", "water_demo": "demo", "phone_call": "order",
    "write_order": "order", "delivery_truck": "order",
    "cash_cod": "order", "stop_wait": "order", "come_closer": "order",
    "goodbye": "closing", "bow_thanks": "closing",
}

SIDES = ("left", "right", "both")
SIDE_BN = {"left": "বাম হাতে", "right": "ডান হাতে", "both": "দুই হাতে"}
HEIGHTS = {"low": 14, "mid": 0, "high": -14}   # angle offset, deg
HEIGHT_BN = {"low": "নিচু", "mid": "", "high": "উঁচু"}
SPEEDS = {"slow": 1.4, "normal": 1.0, "fast": 0.65}  # duration factor
SPEED_BN = {"slow": "ধীরে", "normal": "", "fast": "দ্রুত"}
# expression variant -> (head_tilt_delta, bounce_delta, lean_delta, label_bn)
EXPRESSIONS = {
    "tilt_left": (-6, 0, -2, "মাথা বামে"),
    "tilt_right": (6, 0, 2, "মাথা ডানে"),
    "nod": (5, 1, 3, "মাথা নেড়ে"),
    "lively": (0, 4, 0, "প্রাণবন্ত"),
}

POOL_CAP = 48  # max gestures per segment-type auto-play pool

# Face-expression tier (Live2D/Rocketbox emotion groups idea): brow angle,
# eye size, mouth width rendered by the stage SVG (brows/eyes/mouth).
# face -> (brow_deg, eye_scale, mouth_w, head_delta, bounce_delta, label_bn)
FACES = {
    "smile": (-6, 1.0, 20, 2, 1, "হাসিমুখে"),
    "joyful": (-10, 0.8, 24, -3, 3, "আনন্দে"),
    "surprised": (-18, 1.45, 10, -5, 3, "অবাক মুখে"),
    "serious": (14, 0.9, 12, 3, -1, "গম্ভীর মুখে"),
    "relaxed": (-3, 0.75, 16, 4, 0, "শান্ত মুখে"),
    "confident": (6, 1.05, 18, -2, 1, "আত্মবিশ্বাসে"),
}

# Two-step sequence gestures (LiveTalking action-choreography idea):
# first pose flows into a closing/CTA pose. 30 firsts x 15 seconds = 450.
SEQ_FIRSTS = [
    "wave", "open_welcome", "point_product", "hold_product", "unbox",
    "open_lid", "peel_seal", "tap_product", "smell", "apply_cream",
    "spray", "measure_tape", "squeeze_soft", "stretch_flex", "wear_show",
    "quality_check", "compare_two", "close_to_camera", "explain",
    "present_open", "question", "think", "count_one", "count_two",
    "show_phone", "gift_give", "taste_yum", "idea_bloom", "look_here",
    "framing_box",
]
SEQ_SECONDS = [
    "thumbs_up", "point_down", "nod", "clap", "heart", "thank_you",
    "phone", "cash_cod", "celebrate", "point_camera", "answer",
    "come_closer", "yes_strong", "hand_on_heart", "goodbye",
]


def _clamp(value, lo, hi):
    return max(lo, min(hi, value))


def _shift(arm, offset):
    lo, hi = RANGES["arm_deg"]
    return [_clamp(a + offset, lo, hi) for a in arm]


def _arms(active, mode, side, height_offset):
    """Left/right arm angle pairs for a primitive variant."""
    lead = _shift(active, height_offset)
    lower = _shift(active, height_offset + 18)  # trailing arm, less raised
    if mode == "single":
        if side == "left":
            return lead, list(REST_ARM)
        if side == "right":
            return list(REST_ARM), lead
        return lead, list(lead)
    if mode == "alternate":
        rev = [lead[1], lead[0]]
        if side == "left":
            return lead, _shift(rev, 12)
        if side == "right":
            return _shift(rev, 12), lead
        return lead, rev
    # mode == "both": side picks which arm leads higher
    if side == "left":
        return lead, lower
    if side == "right":
        return lower, lead
    return lead, list(lead)


def _variant(prim, side, height, speed, expression=None):
    (pid, category, label_bn, active, mode, duration, repeat,
     head, bounce, lean, _pools) = prim
    arm_l, arm_r = _arms(active, mode, side, HEIGHTS[height])
    # repeat count follows speed: slow repeats less, fast repeats more
    rep = repeat + {"slow": -1, "normal": 0, "fast": 1}[speed]
    rep = _clamp(rep, 1, RANGES["repeat"][1])
    dur = int(round(duration * SPEEDS[speed] / 50.0)) * 50
    dur = _clamp(dur, *RANGES["duration_ms"])
    head_tilt = head + {"left": -2, "right": 2, "both": 0}[side]
    bounce_px = bounce + {"slow": -1, "normal": 0, "fast": 1}[speed]
    lean_deg = lean + {"left": -1, "right": 1, "both": 0}[side]
    gid = f"{pid}_{side}_{height}_{speed}_x{rep}"
    label = " ".join(p for p in (label_bn, SIDE_BN[side], HEIGHT_BN[height],
                                 SPEED_BN[speed]) if p)
    if expression:
        d_head, d_bounce, d_lean, expr_bn = EXPRESSIONS[expression]
        head_tilt += d_head
        bounce_px += d_bounce
        lean_deg += d_lean
        gid += f"_{expression}"
        label += " " + expr_bn
    return {
        "id": gid,
        "label_bn": label,
        "category": category,
        "source": "generated",
        "primitive": pid,
        "side": side,
        "height": height,
        "speed": speed,
        "duration_ms": dur,
        "repeat": rep,
        "arm_l_deg": arm_l,
        "arm_r_deg": arm_r,
        "head_tilt_deg": _clamp(head_tilt, *RANGES["head_tilt_deg"]),
        "bounce_px": _clamp(bounce_px, *RANGES["bounce_px"]),
        "lean_deg": _clamp(lean_deg, *RANGES["lean_deg"]),
    }


def _face_variant(prim, face):
    brow, eye, mouth, d_head, d_bounce, face_bn = FACES[face]
    g = _variant(prim, "both", "mid", "normal")
    g["id"] = f"{prim[0]}_face_{face}"
    g["label_bn"] = f"{prim[2]} {face_bn}"
    g["face"] = {"expression": face, "brow_deg": brow,
                 "eye_scale": eye, "mouth_w": mouth}
    g["head_tilt_deg"] = _clamp(g["head_tilt_deg"] + d_head,
                                *RANGES["head_tilt_deg"])
    g["bounce_px"] = _clamp(g["bounce_px"] + d_bounce, *RANGES["bounce_px"])
    return g


def _step(prim):
    g = _variant(prim, "both", "mid", "normal")
    return {k: g[k] for k in ("arm_l_deg", "arm_r_deg", "head_tilt_deg",
                              "bounce_px", "lean_deg", "duration_ms")}


def _sequence(first, second):
    steps = [_step(first), _step(second)]
    dur = _clamp(steps[0]["duration_ms"] + steps[1]["duration_ms"],
                 *RANGES["duration_ms"])
    face = "joyful" if second[1] == "emotion" else "smile"
    brow, eye, mouth, _h, _b, _bn = FACES[face]
    return {
        "id": f"seq_{first[0]}_then_{second[0]}",
        "label_bn": f"{first[2]} তারপর {second[2]}",
        "category": "sequence",
        "source": "generated",
        "primitive": first[0],
        "sequence_of": [first[0], second[0]],
        "sequence": steps,
        "face": {"expression": face, "brow_deg": brow,
                 "eye_scale": eye, "mouth_w": mouth},
        "duration_ms": dur,
        "repeat": 0,
        "arm_l_deg": steps[0]["arm_l_deg"],
        "arm_r_deg": steps[0]["arm_r_deg"],
        "head_tilt_deg": steps[0]["head_tilt_deg"],
        "bounce_px": steps[0]["bounce_px"],
        "lean_deg": steps[0]["lean_deg"],
    }


def build_gestures(handmade=None):
    """Build the full gesture library dict. Deterministic, no randomness."""
    if handmade is None:
        handmade = json.loads(HANDMADE_FILE.read_text(encoding="utf-8"))
    segment_type_map = dict(handmade.get("segment_type_map", {}))

    gestures = []
    for g in handmade.get("gestures", []):
        entry = dict(g)
        entry["category"] = HANDMADE_CATEGORIES.get(g["id"], "presenting")
        entry["source"] = "handmade"
        entry["primitive"] = g["id"]
        gestures.append(entry)
    handmade_ids = {g["id"] for g in gestures}

    generated = []
    for prim in PRIMITIVES:
        for side in SIDES:
            for height in HEIGHTS:
                for speed in SPEEDS:
                    generated.append(_variant(prim, side, height, speed))
        # expression tier: both arms, mid height, normal speed
        for expression in EXPRESSIONS:
            generated.append(_variant(prim, "both", "mid", "normal",
                                      expression=expression))
        # face tier: brow/eye/mouth expression on the base pose
        for face in FACES:
            generated.append(_face_variant(prim, face))
    # two-step sequence tier
    by_prim = {p[0]: p for p in PRIMITIVES}
    for first_id in SEQ_FIRSTS:
        for second_id in SEQ_SECONDS:
            generated.append(_sequence(by_prim[first_id],
                                       by_prim[second_id]))
    # a generated id must never shadow a hand-made one
    generated = [g for g in generated if g["id"] not in handmade_ids]
    gestures.extend(generated)

    # Segment-type auto-play pools: canonical hand-made gesture first,
    # then normal-speed generated variants of suitable primitives, so the
    # stream rotates through related gestures instead of one fixed pose.
    pools = {}
    by_id = {g["id"]: g for g in gestures}
    for seg_type, canonical in segment_type_map.items():
        pool = [canonical] if canonical in by_id else []
        # interleave primitives so the capped pool mixes gesture types
        per_prim = []
        for prim in PRIMITIVES:
            if seg_type not in prim[10]:
                continue
            per_prim.append([
                _variant(prim, side, height, "normal")["id"]
                for side in SIDES for height in HEIGHTS])
        for idx in range(9):
            for variants in per_prim:
                gid = variants[idx]
                if gid in by_id and gid not in pool:
                    pool.append(gid)
        # sequences whose closing pose fits this segment type join the pool
        # (reserve the last 12 slots so sequences actually rotate in)
        pool = pool[:POOL_CAP - 12]
        for second_id in SEQ_SECONDS:
            for first_id in SEQ_FIRSTS:
                if (seg_type in by_prim[second_id][10]
                        or seg_type in by_prim[first_id][10]):
                    gid = f"seq_{first_id}_then_{second_id}"
                    if gid in by_id and gid not in pool:
                        pool.append(gid)
        pools[seg_type] = pool[:POOL_CAP]

    categories = {}
    for g in gestures:
        categories[g["category"]] = categories.get(g["category"], 0) + 1

    return {
        "note": ("Gesture library: 48 hand-made + generated parametric "
                 "variants (primitive x side x height x speed + head/face "
                 "expression + two-step sequences). "
                 "Rebuild with: python src/generate_gestures.py "
                 "See docs/GESTURES.md. Do not edit this file by hand; "
                 "edit config/gestures.handmade.json or the primitives in "
                 "src/generate_gestures.py."),
        "total": len(gestures),
        "categories": dict(sorted(categories.items())),
        "segment_type_map": segment_type_map,
        "segment_type_pools": pools,
        "gestures": gestures,
    }


def validate_gestures(data):
    """Schema-check every gesture. Returns a list of error strings."""
    errors = []
    gestures = data.get("gestures", [])
    ids = [g.get("id", "") for g in gestures]
    if len(ids) != len(set(ids)):
        dupes = sorted({i for i in ids if ids.count(i) > 1})
        errors.append(f"duplicate gesture ids: {dupes[:10]}")
    for g in gestures:
        gid = g.get("id", "?")
        for field in ("duration_ms", "repeat", "head_tilt_deg",
                      "bounce_px", "lean_deg"):
            lo, hi = RANGES[field]
            val = g.get(field)
            if not isinstance(val, (int, float)) or not lo <= val <= hi:
                errors.append(f"{gid}: {field}={val!r} outside {lo}..{hi}")
        for field in ("arm_l_deg", "arm_r_deg"):
            arm = g.get(field)
            lo, hi = RANGES["arm_deg"]
            if (not isinstance(arm, list) or len(arm) != 2
                    or any(not isinstance(a, (int, float))
                           or not lo <= a <= hi for a in arm)):
                errors.append(f"{gid}: {field}={arm!r} invalid")
        if not g.get("category"):
            errors.append(f"{gid}: missing category")
        face = g.get("face")
        if face is not None:
            for field in ("brow_deg", "eye_scale", "mouth_w"):
                lo, hi = RANGES[field]
                val = face.get(field)
                if not isinstance(val, (int, float)) or not lo <= val <= hi:
                    errors.append(f"{gid}: face.{field}={val!r} invalid")
            if face.get("expression") not in FACES:
                errors.append(f"{gid}: unknown face expression")
        seq = g.get("sequence")
        if seq is not None:
            if not isinstance(seq, list) or len(seq) != 2:
                errors.append(f"{gid}: sequence must have 2 steps")
            else:
                for step in seq:
                    for field in ("arm_l_deg", "arm_r_deg"):
                        arm = step.get(field)
                        lo, hi = RANGES["arm_deg"]
                        if (not isinstance(arm, list) or len(arm) != 2
                                or any(not lo <= a <= hi for a in arm)):
                            errors.append(f"{gid}: step {field} invalid")
    known = set(ids)
    for seg_type, pool in data.get("segment_type_pools", {}).items():
        for gid in pool:
            if gid not in known:
                errors.append(f"pool {seg_type}: unknown gesture {gid}")
    for seg_type, gid in data.get("segment_type_map", {}).items():
        if gid not in known:
            errors.append(f"segment_type_map {seg_type}: unknown {gid}")
    return errors


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    data = build_gestures()
    errors = validate_gestures(data)
    if errors:
        print("INVALID gesture library:")
        for err in errors[:20]:
            print(" -", err)
        return 1
    counts = ", ".join(f"{k}={v}" for k, v in data["categories"].items())
    if "--check" in argv:
        print(f"OK: {data['total']} gestures ({counts})")
        return 0
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    OUTPUT_FILE.write_text(text, encoding="utf-8")
    print(f"Wrote {OUTPUT_FILE}: {data['total']} gestures ({counts})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
