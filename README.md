# Granthanidhi — Open Multilingual Hindu Scripture Dataset

**Granthanidhi** is a free, open-access, structured JSON dataset of five foundational Hindu scriptures, featuring **script-accurate Sanskrit *śloka* transliterations**, **word-by-word meanings**, and **translations** across Indian and global languages.

---

## Included Scriptures

| Folder | Scripture | Prefix | Hierarchy | Languages | Google Play App |
|---|---|---|---|---:|---|
| `book/bhagavadgita/` | **Srimad Bhagavad Gita** | `bg` | 2-level (`chapter`, `verse`) | **34** | [Install on Google Play](https://play.google.com/store/apps/details?id=com.gitam) |
| `book/bhagavatam/` | **Srimad Bhagavatam** | `sb` | 3-level (`canto`, `chapter`, `verse`) | **13** | [Install on Google Play](https://play.google.com/store/apps/details?id=com.bhagavatam) |
| `book/chaitanyam/` | **Sri Chaitanya Charitamrita** | `cc` | 3-level (`canto`, `chapter`, `verse`) | **13** | [Install on Google Play](https://play.google.com/store/apps/details?id=com.chaitanyam) |
| `book/mahabharatam/` | **Srimad Mahabharat** | `mb` | 3-level (`canto`, `chapter`, `verse`) | **12** | [Install on Google Play](https://play.google.com/store/apps/details?id=com.mahabharatam) |
| `book/ramayanam/` | **Srimad Ramayan** | `vr` | 3-level (`canto`, `chapter`, `verse`) | **12** | [Install on Google Play](https://play.google.com/store/apps/details?id=com.ramayanam) |

> **Mobile Apps:** These datasets power five free Android apps on Google Play—linked in the table above—for reading the scriptures offline across supported languages.

### Language Coverage

- **All 5 books (`12`–`13` languages):**
  - **Indic & Himalayan:** Bengali (`bn`), Gujarati (`gu`), Telugu (`te`), Tamil (`ta`), Kannada (`kn`), Malayalam (`ml`), Odia (`or`), Punjabi (`pa`), Urdu (`ur`), Nepali (`ne`), plus Marathi (`mr` in `bg`, `sb`, `cc`)
  - **English (`en`)** and **Hindi (`hi` in `bg`, `sb`, `cc`)**
- **Bhagavad Gita (`34` languages total):**
  - All of the above, plus:
  - **Cyrillic & Greek:** Russian (`ru`), Ukrainian (`uk`), Bulgarian (`bg`), Belarusian (`be`), Serbian (`sr`), Greek (`el`)
  - **European & Global:** Spanish (`es`), French (`fr`), German (`de`), Italian (`it`), Portuguese (`pt`), Dutch (`nl`), Polish (`pl`), Czech (`cs`), Swedish (`sv`), Hungarian (`hu`), Romanian (`ro`), Indonesian (`id`), Turkish (`tr`), Chinese (`zh`), Japanese (`ja`)

---

## Translation & Literary Fidelity

A key design decision in this dataset is **using Hindi (`hi`) as the source language** for Indic and English translations rather than pivoting through English:

- **High Literary & Philosophical Accuracy:** Because Hindi shares a deep Sanskritic lexical base (*tatsama* and *tadbhava* terminology), grammatical structures, and cultural-philosophical idioms with Sanskrit and other Indian languages, translating from Hindi preserves nuanced dharmic, yogic, and narrative terms with analytically higher fidelity than an English-pivot pipeline.
- **Script-Accurate Verses (`sloka_mode`):** Sanskrit *ślokas* are transliterated directly from Devanagari/IAST into each reader's native script using **Aksharamukha**:
  - `indic`: Native Indian scripts (Bengali, Gujarati, Telugu, Tamil, Kannada, Malayalam, Odia, Gurmukhi, Perso-Arabic Urdu, Devanagari)
  - `cyrillic`: Cyrillic script for Russian, Ukrainian, Bulgarian, Belarusian, and Serbian
  - `iast`: Standard Roman IAST diacritics for English and Latin-script European/global languages
  - `original`: Original Devanagari retained for Greek (`el`), Chinese (`zh`), and Japanese (`ja`)

### Pipeline & Model Credits

- **Indic & English Translations:** [AI4Bharat IndicTrans2](https://github.com/AI4Bharat/IndicTrans2)
- **Global & European Translations:** Google `TranslateGemma`
- **Script Transliteration:** [Aksharamukha](https://github.com/virtualvinodh/aksharamukha-python)

> **Disclaimer:** Translations and transliterations are generated using neural machine translation and automated transliteration pipelines and have not been exhaustively proofread by human scholars. Please cross-check critical verses against traditional editions.

---

## Repository Structure

```text
granthanidhi/
├── book/
│   ├── bhagavadgita/       # 34 language JSON files (bg_<lang>.json)
│   ├── bhagavatam/         # 13 language JSON files (sb_<lang>.json)
│   ├── chaitanyam/         # 13 language JSON files (cc_<lang>.json)
│   ├── mahabharatam/       # 12 language JSON files (mb_<lang>.json)
│   └── ramayanam/          # 12 language JSON files (vr_<lang>.json)
├── schema/
│   └── slim_v1.schema.json # Official JSON Schema (Draft 2020-12)
├── scripts/
│   └── zip_books.py        # Utility to create per-file .zip archives
├── .gitignore
├── LICENSE                 # CC-BY-4.0 (Dataset & Documentation)
├── LICENSE-CODE            # MIT License (Scripts & Code)
└── README.md
```

---

## JSON Schema (`slim_v1`)

Every file conforms to [`schema/slim_v1.schema.json`](schema/slim_v1.schema.json) and has the following top-level structure:

- `_metadata`: Book metadata, language codes, `sloka_mode`, `translator_backend`, and item `counts`.
- `canto` *(3-level books only)*: Array of cantos/kandas/parvas (`id`, `cantono`, `cantoname`, `chaptercount`, `versecount`).
- `chapter`: Array of chapters (`id`, optional `cantono`, `chapterno`, `chaptername`, `versecount`).
- `verse`: Array of verses (`id`, optional `cantono`, `chapterno`, `verseno`, `indexno`, `verse`, `wordmeaning`, `translation`, `purport`, `chaptercomplete`).

### Quick Usage (Python)

```python
import json
from pathlib import Path

data = json.loads(Path("book/bhagavadgita/bg_en.json").read_text(encoding="utf-8"))
print(data["_metadata"]["title"], "verses:", data["_metadata"]["counts"]["verse"])

first_verse = data["verse"][0]
print(first_verse["indexno"], first_verse["verse"])
print("Translation:", first_verse["translation"])
```

---

## Creating `.zip` Archives

To generate compressed `.zip` archives for distribution or GitHub Releases:

```bash
# Recommended: 5 book bundles -> ./dist/<book>.zip (git-ignored)
python scripts/zip_books.py --bundle

# Individual per-language zips -> ./dist/<book>/<book>_<lang>.zip
python scripts/zip_books.py

# Or write each .zip alongside its source .json
python scripts/zip_books.py --in-place
```

---

## License

- **Dataset & Documentation:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE)
- **Code & Scripts (`scripts/`):** [MIT License](LICENSE-CODE)
