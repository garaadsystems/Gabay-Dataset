import re
import pandas as pd

NOISE_PATTERNS = [
    r"copyright\s*[©\(c\)]+.*",
    r"all rights reserved.*",
    r"[\w\.-]+@[\w\.-]+\.\w+",      # email addresses
    r"www\.doollo\.com.*",
    r"doollo\.com.*",
    r"home\s*\|?\s*back\s*\|?\s*next",
    r"^\s*\|\s*$",
    r"click here.*",
    r"last updated.*",
    r"page \d+ of \d+",
    r"^\s*\d+\s*$",                  # bare numbers
]
NOISE_RE = re.compile("|".join(NOISE_PATTERNS), re.IGNORECASE)


POEM_TYPE_RULES = [
    ("Jiifto",    re.compile(r"jiifto",    re.IGNORECASE)),
    ("Geeraar",   re.compile(r"geeraar",   re.IGNORECASE)),
    ("Buraanbur", re.compile(r"buraanbur", re.IGNORECASE)),
]

THEME_RULES = [
    ("Jacayl (Love)",          re.compile(r"jacayl|jacaylka",                       re.IGNORECASE)),
    ("Dagaal (War/Struggle)",  re.compile(r"dagaal|halgan",                          re.IGNORECASE)),
    ("Waddaniyad (Patriotism)",re.compile(r"wadan|dalka|hooyo\s*wadan",             re.IGNORECASE)),
    ("Dabiici (Nature)",       re.compile(r"dabiici|roob|xiddig|buur|badda|hawo",   re.IGNORECASE)),
    ("Diinta (Religion)",      re.compile(r"diinta|alle|ilaah|nabi|islaam",         re.IGNORECASE)),
]


def clean_text(raw_text: str) -> str:
    lines = raw_text.splitlines()
    cleaned = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Skip lines that match noise
        if NOISE_RE.search(line):
            continue
        # Skip very short lines
        if len(line) < 5:
            continue
        # Normalize whitespace within the line
        line = re.sub(r"\s{2,}", " ", line)
        cleaned.append(line)
    return "\n".join(cleaned)


def detect_poem_type(title: str, text: str) -> str:
    combined = f"{title} {text}"
    for ptype, pattern in POEM_TYPE_RULES:
        if pattern.search(combined):
            return ptype
    return "Gabay"


def detect_theme(title: str, text: str) -> str:
    combined = f"{title} {text}"
    for theme, pattern in THEME_RULES:
        if pattern.search(combined):
            return theme
    return "Guud (General)"


def clean_dataset(raw_poems: list) -> tuple[pd.DataFrame, int]:
    df = pd.DataFrame(raw_poems)

    before = len(df)
    df.drop_duplicates(subset=["source_url"], inplace=True)
    dupes_removed = before - len(df)

    df["text"] = df["text"].apply(clean_text)
    df["title"] = df["title"].str.strip()

    # Drop rows where cleaning left no text
    df = df[df["text"].str.len() > 20].copy()

    df["poem_type"] = df.apply(lambda r: detect_poem_type(r["title"], r["text"]), axis=1)
    df["theme"] = df.apply(lambda r: detect_theme(r["title"], r["text"]), axis=1)

    df.reset_index(drop=True, inplace=True)
    return df, dupes_removed


def build_research_csv(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["id"] = [f"{i+1:04d}" for i in range(len(out))]
    out["text_pipe"] = out["text"].apply(lambda t: " | ".join(
        line.strip() for line in t.splitlines() if line.strip()
    ))
    return out[["id", "title", "poet_name", "poem_type", "theme", "text_pipe", "source_url", "notes"]].rename(
        columns={"text_pipe": "text"}
    )


def build_training_csv(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, row in df.iterrows():
        text_out = " | ".join(
            line.strip() for line in row["text"].splitlines() if line.strip()
        )
        base = {
            "poet_name": row["poet_name"],
            "title":     row["title"],
            "poem_type": row["poem_type"],
            "theme":     row["theme"],
            "output":    text_out,
        }
        rows.append({**base, "input": f"Qor gabay Soomaali ah oo uu qoray {row['poet_name']}"})
        rows.append({**base, "input": f"Ii sii gabayga cinwaankiisu yahay '{row['title']}'"})
        rows.append({**base, "input": f"Write a Somali poem in the style of {row['poet_name']} about {row['theme']}"})

    return pd.DataFrame(rows, columns=["input", "output", "poet_name", "title", "poem_type", "theme"])
