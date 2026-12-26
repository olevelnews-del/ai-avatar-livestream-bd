# Gesture library — 4,938 gestures

The stage avatar has **4,938 playable gestures** in
`config/gestures.json`. This doc explains where they come from, honestly.
(Round 1 was 1,350; round 2 added 3,588 more after researching online
sources — see "Sources consulted" below.)

## How the 4,938 are composed

| Part | Count | Source |
|---|---|---|
| Hand-made gestures | 48 | `config/gestures.handmade.json`, written one by one (wave, point_price, hold_product_both, cash_cod, …) |
| Primitive variants | 3,240 | 120 gesture primitives × side (3) × height (3) × speed (3) |
| Head-expression variants | 480 | 120 primitives × 4 (tilt_left, tilt_right, nod, lively) |
| Face-expression variants | 720 | 120 primitives × 6 faces (smile, joyful, surprised, serious, relaxed, confident) — brow angle, eye size, mouth width on the stage SVG |
| Two-step sequences | 450 | 30 opening/demo poses × 15 closing/CTA poses, keyframed pose 1 → pose 2 (`seq_unbox_then_thumbs_up`) |
| **Total** | **4,938** | built by `src/generate_gestures.py` |

The 120 primitives are real selling/demo gestures in 10 categories
(+ sequence). Round 2 added 78 primitives researched online, e.g.
demo actions (unbox, open_lid, peel_seal, tap_product, smell,
apply_cream, spray, wipe_clean, measure_tape, squeeze_soft,
stretch_flex, fold_cloth, wear_show, plant_seed, mix_soil, cook_stir,
quality_check, compare_two, close_to_camera), order/phone/money
(pack_box, tape_box, hand_over, receive_money, count_money, scan_qr,
show_phone, scroll_phone, type_message, delivery_bike, gift_give,
knock_door, more_please), emotion/lifestyle (taste_yum, eat_bite,
drink_sip, sleep_pose, exercise, sing, dance_step, laugh, yawn,
award_win, shield_trust, hand_on_heart), presenter gestures (steeple,
chop_point, pinch_detail, framing_box, open_palms_up, palms_down_calm,
beat_flick, idea_bloom, finger_tap_table, hands_on_hips, arms_folded)
and clear sign-inspired gestures (yes_strong, no_soft, all_done,
listen_ear, wait_palm, beckon).

Each primitive is crossed with:

- **side** — left / right / both: which arm leads. Real angle changes.
- **height** — low / mid / high: arms raised 14° less / normal / 14° more.
- **speed** — slow / normal / fast: duration ×1.4 / ×1.0 / ×0.65 and
  repeat count −1 / normal / +1.
- **head expression** — tilt/nod/lively head, bounce and lean changes.
- **face** — brow/eye/mouth expression rendered on the avatar face.
- **sequence** — two poses keyframed in one gesture (demo → CTA etc.).

Names are systematic and searchable:
`point_price_left_mid_fast_x3`, `wave_face_surprised`,
`seq_unbox_then_thumbs_up`.

Category totals: demo 1,304, order 821, emotion 635, presenting 635,
sequence 450, qa 339, pointing 301, counting 188, greeting 151,
closing 114.

## Sources consulted (round 2 research)

Ideas/names/categories only — no motion data, assets or code copied;
every pose is our own parametric angles. We read pages, docs, video
descriptions/summaries and animation-name lists; we did not literally
watch video frames.

- Baidu / Luo Yonghao digital-human livestream reports — 8,000+
  pre-generated gestures incl. finger taps on the desk, arm moves,
  head nods, posture/chair shifts, eye contact; co-host interaction:
  https://biz.chosun.com/en/en-international/2025/06/16/3FJ5LZJEL5D43BCM56PAT6UZLY/
  and http://epaper.chinadaily.com.cn/a/202507/28/WS6886c411a310af1daa82562f.html
  → finger_tap_table, tap_product, nod/yes_strong, idle_look_around,
  sequence (action choreography) idea.
- TikTok LIVE presenter / product-demo guides — hold product up, turn
  it round, point at the feature, close to camera, peel seal, tap
  casing, open/uncap, apply on skin, bend/shake to show quality,
  point down to the product anchor at the end:
  https://novaro.agency/blog/tiktok-live-presenter-tips ,
  https://domma.ai/blog/en/how-to-script-a-tiktok-shop-asmr-product-demo-that-converts ,
  https://palco.mesitri.com/en/artigos/product-demo-on-tiktok-live
  → unbox, peel_seal, close_to_camera, apply_cream, squeeze_soft,
  stretch_flex, seq_*_then_point_down.
- Mixamo animation library categories/names (gestures, emotions,
  idle, talking, pointing, waving, thumbs up, dance, phone):
  https://schoolofmotion.com/blog/why-mixamo-is-still-one-of-the-best-animation-resources
  and a Mixamo-ready pack's clip list (talk_explain, shrug, think,
  scratch_head, beckon, eat, stir_pot, count_coins, knock_door,
  farm_plant_seeds, farm_watering, wash_clothes):
  https://hadukis.itch.io/medieval-npc-animation-pack
  → scratch_head, beckon, eat_bite, cook_stir, count_money,
  knock_door, plant_seed, garden_water, wash_hands, dance_step.
- Microsoft Rocketbox (MIT) shared animation clips — idle, breathe,
  look_around, yawn, talk, listen, wave, phone_talk, phone_text,
  drink, newspaper, knock_door, work_table; expressions smile/laugh/
  excited/confident/serious/surprised:
  https://discourse.threejs.org/t/rocketbox-threejs-the-115-microsoft-rocketbox-avatars-as-small-gltf-files-with-25-shared-animations-and-a-loader/99008
  and https://github.com/memoriesrohit/avatar-studio
  → idle_look_around, yawn, drink_sip, scroll_phone, face tier.
- Live2D / VTuber motion groups and emotion mapping — idle, tap_body,
  pinch_in/out, shake, flick_head; neutral/happy/sad/angry/relaxed/
  surprised expressions and motion groups; motion sequences:
  https://docs.live2d.com/4.2/en/cubism-editor-manual/motion-setting/ ,
  https://docs.aituberkit.com/en/guide/character/live2d ,
  https://docs.llmvtuber.com/en/docs/user-guide/live2d/
  → face tier (6 expressions), sequence tier, laugh/surprise poses.
- Presenter hand-gesture manuals — open palms, counting fingers,
  precision pinch, steeple, chopping, palm-down calm, framing,
  weighing scales, idea unfolding, beat flicks:
  https://peacheypublications.com/body-language-understanding-hand-gestures ,
  http://scielo.org.za/pdf/it/n33/08.pdf ,
  https://ultrahosting.aryehnielsen.com/gestures/palette.html
  → steeple, chop_point, pinch_detail, framing_box, open_palms_up,
  palms_down_calm, beat_flick, idea_bloom, count_four/five.
- Sign-inspired clear gestures (ASL basics lists) — hello, thank you,
  please (chest circle), yes (fist nod), no, more (fingertips tap),
  finished/all done (hands flip out), eat, drink, help, sleep:
  https://signlessons.space/asl-basics/basic-asl-signs/ ,
  https://signlanguage-translator.com/learn/essential-asl-signs-for-beginners/
  → yes_strong, no_soft, more_please, all_done, eat_bite, drink_sip,
  sleep_pose, hand_on_heart. (Inspired-by only; not certified sign
  language and not presented as such.)
- LiveTalking (Apache-2.0) — action choreography: custom actions when
  not speaking, interruptible digital human for 24/7 live commerce:
  https://github.com/lipku/LiveTalking/blob/main/README-EN.md
  → sequence tier + pool rotation design.

## Honest note: parametric, not motion-captured

Baidu's Luo Yonghao avatar had ~8,000 gestures **motion-captured from a
human** and baked into a realistic video avatar. Ours are **parametric
combinations** for our animated SVG stage. The difference is real: our
avatar is a cartoon with two arms, head tilt, lean, bounce and a simple
face — it will never look like a captured human.

What is *not* fake: every one of the 4,938 entries carries real
arm/head/body (and where present face/sequence) parameters inside the
stage's supported ranges, the generator validates all of them, and the
stage animates any gesture id it is sent — including face expressions
(brows/eyes/mouth) and two-step sequences (keyframed). There are no
placeholder or duplicate-name rows; variants measurably differ in
angles, duration, repeat, face or sequence (covered by tests).

## How gestures play live

- **Auto-play pools**: each segment type (hook, intro, demo, price,
  trust, qa, faq, cta, order, urgency, transition, closing, message,
  script) has a pool of up to 48 related gestures in
  `segment_type_pools`, canonical hand-made gesture first, sequences
  reserved in the last slots. The server rotates randomly through the
  pool, never repeating the same gesture twice in a row for a type.
- **Controller** (`/control`): search box (id, Bangla label, category),
  category filter with counts, 60 gestures per page with prev/next, and
  a 🎲 random gesture button (respects the selected category). Search
  over 4,938 entries is a simple scan and answers in ~10ms locally;
  `/api/state` sends only count + categories, not the full list.
- **API**: `GET /api/gestures?q=seq_unbox&category=sequence&limit=60&offset=0`,
  `POST /api/control {"action":"gesture","gesture":"seq_unbox_then_thumbs_up"}`,
  `POST /api/control {"action":"gesture_random","category":"demo"}`.

## Regenerating / extending

```bash
python src/generate_gestures.py           # rebuild config/gestures.json
python src/generate_gestures.py --check   # validate + counts, no write
```

Deterministic: same input, byte-identical output (tested). One new
primitive now adds 27 + 4 + 6 = 37 gestures. Do not edit
`config/gestures.json` by hand; it is generated.
