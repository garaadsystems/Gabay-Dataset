import os
import sys
import pandas as pd
from pathlib import Path

from scraper import scrape_all
from cleaner import clean_dataset, build_research_csv, build_training_csv

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

RESEARCH_CSV  = DATA_DIR / "doollo_poems.csv"
TRAINING_CSV  = DATA_DIR / "training_data.csv"


def print_summary_table(df: pd.DataFrame):
    counts = (
        df.groupby("poet_name")
        .size()
        .reset_index(name="poems")
        .sort_values("poems", ascending=False)
    )
    print("\n" + "=" * 40)
    print(f"{'Poet':<28} {'Poems':>6}")
    print("-" * 40)
    for _, row in counts.iterrows():
        print(f"{row['poet_name']:<28} {row['poems']:>6}")
    print("=" * 40)
    print(f"{'TOTAL':<28} {counts['poems'].sum():>6}")
    print()


def main():
    print("=" * 50)
    print("  Somali Poetry Dataset Builder — doollo.com")
    print("=" * 50 + "\n")

    # ── 1. Scrape ──────────────────────────────────────────
    print("Step 1: Scraping poems...")
    raw_poems, poet_counts = scrape_all()

    num_poets = len([p for p, c in poet_counts.items() if c > 0])
    print(f"\nScraped {len(raw_poems)} poems from {num_poets} poets")

    if not raw_poems:
        print("ERROR: No poems scraped. Check your internet connection and try again.")
        sys.exit(1)

    # ── 2. Clean ───────────────────────────────────────────
    print("\nStep 2: Cleaning data...")
    clean_df, dupes_removed = clean_dataset(raw_poems)
    print(f"Cleaned data: {len(clean_df)} poems kept, {dupes_removed} duplicates removed")

    # ── 3. Save CSVs ───────────────────────────────────────
    print("\nStep 3: Saving CSV files...")

    research_df = build_research_csv(clean_df)
    research_df.to_csv(RESEARCH_CSV, index=False, encoding="utf-8-sig")
    print(f"  Saved: {RESEARCH_CSV}  ({len(research_df)} rows)")

    training_df = build_training_csv(clean_df)
    training_df.to_csv(TRAINING_CSV, index=False, encoding="utf-8-sig")
    print(f"  Saved: {TRAINING_CSV}  ({len(training_df)} rows = {len(clean_df)} poems × 3)")

    # ── 4. Summary table ───────────────────────────────────
    print_summary_table(clean_df)

    # ── 5. Preview ─────────────────────────────────────────
    print("Preview — first 3 rows of doollo_poems.csv:")
    print("-" * 60)
    preview = research_df.head(3).copy()
    for _, row in preview.iterrows():
        print(f"  ID:     {row['id']}")
        print(f"  Title:  {row['title']}")
        print(f"  Poet:   {row['poet_name']}")
        print(f"  Type:   {row['poem_type']}")
        print(f"  Theme:  {row['theme']}")
        snippet = row['text'][:120].replace("\n", " | ")
        print(f"  Text:   {snippet}...")
        print(f"  URL:    {row['source_url']}")
        print()

    print("Done! Files saved to data/")


if __name__ == "__main__":
    main()
