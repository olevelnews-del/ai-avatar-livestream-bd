# Script chunk library (part 3 of 4)

China-style avatar selling loops script chunks — hook, product intro,
demo, price, Q&A, order call — instead of one fixed script, so a long
stream does not repeat the same lines. `config/script-library.json`
holds our Bangla chunk library: **112 lines** across 10 categories
(hook 16, intro 12, demo 10, price 12, trust 10, qa 10, cta 16,
urgency 8, transition 10, closing 8), all original lines written for
this project.

## How it runs

- Enable per product in `config/products.json`: `"use_script_library": true`
  (the example second product already has it on).
- The loop follows `sequence` (hook → intro → demo → price → trust →
  qa → cta → transition), then rotates to the next product.
- `ChunkRotator` never repeats a line in a category until every line
  in that category has played; rotation state survives product switches,
  so the next visit to a product uses fresh lines.
- Placeholders filled per product: `{product}` `{price}` `{offer}`
  `{whatsapp}`.
- Each chunk type drives its gesture (hook→wave, price→point_price,
  cta→point_down…) and voice preset (hook energetic, price slow/clear,
  cta urgent) — see `config/gestures.json` / `config/voices.json`.
- `python src/generate_voice.py` pre-generates voice for every library
  chunk of library-enabled products (ids `lib-<product>-<type>-<n>`),
  so the loop also runs offline from cached MP3s. That is ~112 files
  per library product; generate once, reuse every stream.
- Products without the flag keep their hand-written `segments` exactly
  as before (backward compatible).

## Honesty rules for chunks

- Urgency lines are conditional ("স্টক থাকা পর্যন্ত…") — delete or edit
  any line whose stock/offer fact is not true today.
- Trust lines promise only what we do (COD, confirm before payment,
  one WhatsApp number). No fake reviews, viewers, or countdowns.
- Price chunks speak whatever `price`/`offer` say — keep them real and
  current, or keep the "দাম জানতে WhatsApp করুন" placeholder.
