# Gesture library — 1,350 gestures

The stage avatar has **1,350 playable gestures** in
`config/gestures.json`. This doc explains where they come from, honestly.

## How the 1,350 are composed

| Part | Count | Source |
|---|---|---|
| Hand-made gestures | 48 | `config/gestures.handmade.json`, written one by one (wave, point_price, hold_product_both, cash_cod, …) |
| Primitive variants | 1,134 | 42 gesture primitives × side × height × speed |
| Expression variants | 168 | 42 primitives × 4 expressions |
| **Total** | **1,350** | built by `src/generate_gestures.py` |

The 42 primitives are real selling gestures in 9 categories:
greeting (wave, welcome_bow, salute, open_welcome), pointing
(point_product, point_price, point_down, point_up, point_camera,
point_side), presenting (present_open, explain, talk, shrug), demo
(hold_product, show_size, weigh, pour, mix, water, rotate_product),
counting (count_one/two/three), emotion (thumbs_up, clap, celebrate,
heart, surprise), qa (question, answer, think, listen, nod), order
(phone, write_order, delivery, cash_cod, come_closer, stop_wait),
closing (goodbye, thank_you).

Each primitive is crossed with:

- **side** — left / right / both: which arm leads. Real angle changes:
  one-arm gestures rest the other arm, two-arm gestures raise the
  leading arm higher, alternate gestures swap phase.
- **height** — low / mid / high: arms raised 14° less / normal / 14° more.
- **speed** — slow / normal / fast: duration ×1.4 / ×1.0 / ×0.65 and
  repeat count −1 / normal / +1.
- **expression** (extra tier) — tilt_left, tilt_right, nod, lively:
  head tilt, bounce and lean changes on top of the both/mid/normal pose.

Names are systematic and searchable:
`point_price_left_mid_fast_x3`, `wave_right_high_slow_x2`,
`clap_both_mid_normal_x4_lively` — primitive_side_height_speed_xRepeat.

Category totals: demo 226, order 193, pointing 191, emotion 161,
qa 161, presenting 130, greeting 127, counting 96, closing 65.

## Honest note: parametric, not motion-captured

Baidu's Luo Yonghao avatar had ~8,000 gestures **motion-captured from a
human** and baked into a realistic video avatar. Ours are **parametric
combinations** for our animated SVG stage. The difference is real: our
avatar is a cartoon with two arms, head tilt, lean and bounce — it will
never look like a captured human.

What is *not* fake: every one of the 1,350 entries carries real
arm/head/body transform parameters inside the stage's supported ranges
(arm −180°..0°, head tilt ±12°, bounce 0..10px, lean ±10°,
duration 500..4000ms), the generator validates all of them, and the
stage animates any gesture id it is sent. There are no placeholder or
duplicate-name rows; side/height/speed variants measurably differ in
angles, duration and repeat count (covered by tests).

## How gestures play live

- **Auto-play pools**: each segment type (hook, intro, demo, price,
  trust, qa, faq, cta, order, urgency, transition, closing, message,
  script) has a pool of up to 36 related gestures in
  `segment_type_pools`, canonical hand-made gesture first. The server
  rotates randomly through the pool, never repeating the same gesture
  twice in a row for a type — so a price segment might point at the
  price card left-handed and fast once, both-handed and slow next loop.
- **Controller** (`/control`): search box (id, Bangla label, category),
  category filter with counts, 60 gestures per page with prev/next, and
  a 🎲 random gesture button (respects the selected category). Clicking
  a gesture plays it on stage immediately via `/api/control`.
- **API**: `GET /api/gestures?q=wave&category=greeting&limit=60&offset=0`,
  `POST /api/control {"action":"gesture","gesture":"wave_right_high_fast_x4"}`,
  `POST /api/control {"action":"gesture_random","category":"demo"}`.

## Regenerating / extending

```bash
python src/generate_gestures.py           # rebuild config/gestures.json
python src/generate_gestures.py --check   # validate + counts, no write
```

Deterministic: same input, byte-identical output (tested). To extend:

- Add a hand-made gesture to `config/gestures.handmade.json`
  (and its category in `HANDMADE_CATEGORIES`), then regenerate.
- Add a primitive to `PRIMITIVES` in `src/generate_gestures.py` —
  one new primitive adds 27 + 4 = 31 gestures. To reach 8,000 like
  Baidu you would need ~250 primitives or wider axes; the generator
  structure supports it, but more primitives only help if each one is a
  genuinely different selling motion.
- Do not edit `config/gestures.json` by hand; it is generated.
