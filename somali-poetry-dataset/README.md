# Somali Poetry Dataset — doollo.com

## English Description

A curated dataset of classical and modern Somali poetry scraped from [doollo.com](https://www.doollo.com), one of the most comprehensive online archives of Somali literary works. The dataset includes poems from 15 notable Somali poets, cleaned and structured for both research and AI fine-tuning purposes.

## Sharaxaad Soomaali (Somali Description)

Xogtan waxay ka koobantahay gabayada Soomaaliyeed ee hore iyo kuwa casriga ah ee laga soo qaatay doollo.com — gal weyn oo suugaanta Soomaaliyeed. Xogtu waxay ka kooban tahay gabayada 15 kii gabayaa caanka ah, laguna nadiifiyey loogu talagalay cilmiga iyo tababarada AI.

---

## Dataset Statistics

| File | Rows | Description |
|------|------|-------------|
| `data/doollo_poems.csv` | 170 | Research-format poems |
| `data/training_data.csv` | 510 | AI fine-tuning pairs (3 prompts × 170 poems) |

302 poem pages scraped → 128 duplicates removed → **170 unique poems** kept.

### Poets Covered

| Poet | # Poems |
|------|---------|
| Cabdullaahi Dhoodaan | 56 |
| Sayid Maxamed | 34 |
| Qamaan Bulxan | 19 |
| M.C. Dage | 15 |
| Raage Ugaas | 14 |
| M.C. Beenaleey | 10 |
| Kaadheeri | 8 |
| Xuseen Cabdi Xalane | 7 |
| Singub | 5 |
| Buraale Cali Seexde | 1 |
| Xuseen Dhiqle | 1 |
| **Total** | **170** |

---

## CSV Column Descriptions

### doollo_poems.csv

| Column | Description |
|--------|-------------|
| `id` | Zero-padded 4-digit ID (e.g. `0001`) |
| `title` | Poem title extracted from the page |
| `poet_name` | Name of the poet |
| `poem_type` | Genre: `Gabay`, `Jiifto`, `Geeraar`, or `Buraanbur` |
| `theme` | Detected theme (Love, War, Patriotism, Nature, Religion, General) |
| `text` | Poem lines joined with ` \| ` as separator |
| `source_url` | Original URL on doollo.com |
| `notes` | Any scraping notes |

### training_data.csv

| Column | Description |
|--------|-------------|
| `input` | Prompt in Somali or English |
| `output` | The full poem text (training target) |
| `poet_name` | Poet name (for filtering) |
| `title` | Poem title (for filtering) |
| `poem_type` | Genre |
| `theme` | Theme |

Each poem generates 3 training rows with prompts:
1. `"Qor gabay Soomaali ah oo uu qoray {poet_name}"` (Somali — poet style)
2. `"Ii sii gabayga cinwaankiisu yahay '{title}'"` (Somali — by title)
3. `"Write a Somali poem in the style of {poet_name} about {theme}"` (English)

---

## How to Use for AI Fine-Tuning

### With Hugging Face / transformers

```python
import pandas as pd
from datasets import Dataset

df = pd.read_csv("data/training_data.csv")

# Format as instruction-tuning pairs
df["text"] = df.apply(
    lambda r: f"### Instruction:\n{r['input']}\n\n### Response:\n{r['output']}",
    axis=1
)

dataset = Dataset.from_pandas(df[["text"]])
dataset.push_to_hub("your-username/somali-poetry")
```

### With OpenAI fine-tuning format (JSONL)

```python
import json, pandas as pd

df = pd.read_csv("data/training_data.csv")
with open("training.jsonl", "w", encoding="utf-8") as f:
    for _, row in df.iterrows():
        record = {
            "messages": [
                {"role": "user",      "content": row["input"]},
                {"role": "assistant", "content": row["output"]},
            ]
        }
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
```

### Filter by poet or genre

```python
df = pd.read_csv("data/doollo_poems.csv")

# Only Gabay poems
gabay = df[df["poem_type"] == "Gabay"]

# Love poems by Sayid Maxamed
love_sayid = df[(df["theme"] == "Jacayl (Love)") & (df["poet_name"] == "Sayid Maxamed")]
```

---

## Running the Scraper

```bash
# Install dependencies
pip install requests beautifulsoup4 pandas tqdm

# Run everything
python main.py
```

The scraper sleeps 1 second between requests to be respectful to the source server.

---

## Credits & License

- **Source**: All poems scraped from [doollo.com](https://www.doollo.com) — a free online archive dedicated to preserving Somali poetry and literature. Full credit to the doollo.com team for their invaluable work in digitizing Somali cultural heritage.
- **Dataset compilation**: Automated scraping and structuring by this project.
- **Usage**: This dataset is intended for educational, research, and AI development purposes. Please credit doollo.com when using this data.

> *"Gabaygu waa hiddaha iyo dhaqanka Soomaaliyeed."*
> ("Poetry is the culture and heritage of the Somali people.")
