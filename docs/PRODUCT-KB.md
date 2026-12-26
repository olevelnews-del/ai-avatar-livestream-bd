# Product knowledge system (part 4 of 4)

The China-style reference system held ~13,000 product descriptions and
answered comments from it. Ours is the same idea, honestly scaled:
a JSON knowledge base + CSV importer that holds thousands of products
and answers comment questions by keyword search (Bangla / English /
Banglish). No embeddings, no API cost, runs on the i3.

## Files

- `config/product-kb.example.json` — schema + examples (cocopeat with
  placeholder price, 3 clearly-marked example products).
- `config/product-kb.json` — your real KB (create by importing CSV;
  the server prefers this file when present).
- `config/products.sample.csv` — import template.
- `src/import_products.py` — CSV → KB importer.

## Schema (per product)

```json
{
  "id": "cocopeat-kit",
  "name": "কোকোপিট স্টার্টার কিট",
  "example": false,
  "price": "দাম জানতে WhatsApp করুন",
  "offer": "ঢাকায় ক্যাশ অন ডেলিভারি",
  "sizes": ["স্টার্টার কিট"],
  "delivery": "ঢাকায় COD, বাইরে WhatsApp-এ জানুন",
  "cod": true,
  "whatsapp": "01XXXXXXXXX",
  "keywords": ["কোকোপিট", "cocopeat", "kokopit", "টব", "গাছ"],
  "faq": [
    {"id": "use", "keywords": ["ব্যবহার", "কীভাবে", "kivabe"],
     "answer": "শুকনো কোকোপিটে পানি দিলে ফুলে ওঠে…"}
  ]
}
```

Rules: real price only with stock in hand; example products stay marked
`"example": true` with `EXAMPLE_PRICE` until replaced; WhatsApp number
must be the real order number before streaming.

## Import from CSV (grow to thousands)

```bash
python src/import_products.py config/products.sample.csv
# -> config/product-kb.json
python src/import_products.py my-5000-products.csv --merge-products
# -> KB + adds missing products to products.json as script-library loops
```

CSV columns: `id,name,price,offer,sizes,delivery,cod,whatsapp,keywords`
plus any `faq_<topic>` columns (cell = spoken answer). `sizes` and
`keywords` are semicolon-separated. Duplicate ids are made unique,
never dropped. A spreadsheet exported to CSV is the easiest way to
maintain a big catalogue.

## How comment answering works

Operator pastes a comment in the controller FAQ box → server searches
**KB first** (`core.kb_search`): per-product FAQ entries, then generic
field answers (price / delivery / COD / order / sizes) for the
best-matching product, with the currently-shown product winning ties.
No KB hit → falls back to `config/faq.json`. No hit at all → operator
answers manually and adds the Q&A to the KB for next time. Every answer
is queued at FAQ priority and spoken with the `answer_point` gesture.
