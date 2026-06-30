import re
import argparse
import pandas as pd


REQUIRED_COLUMNS = {"name", "review_text", "review_rating", "review_datetime_utc"}

EMOJI_PATTERN = re.compile(
    "["
    "\U0001F600-\U0001F64F"
    "\U0001F300-\U0001F5FF"
    "\U0001F680-\U0001F6FF"
    "\U0001F1E0-\U0001F1FF"
    "\U00002702-\U000027B0"
    "\U000024C2-\U0001F251"
    "]+",
    flags=re.UNICODE,
)


def strip_emojis(text: str) -> str:
    return EMOJI_PATTERN.sub("", text)


def normalize_restaurant_name(name: str) -> str:
    name = name.strip()
    name = re.sub(r"\s+", " ", name)
    return name.title()


def clean(df: pd.DataFrame, remove_emojis: bool = False) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df[["name", "review_text", "review_rating", "review_datetime_utc"]].copy()
    df = df.rename(columns={"name": "restaurant_name"})

    df["restaurant_name"] = df["restaurant_name"].apply(
        lambda x: normalize_restaurant_name(x) if isinstance(x, str) else x
    )

    empty_mask = df["review_text"].isnull() | (df["review_text"].str.strip() == "")
    empty_count = int(empty_mask.sum())
    if empty_count:
        print(f"Dropping {empty_count} empty reviews.")
    df = df[~empty_mask].copy()

    df["review_text"] = (
        df["review_text"]
        .str.lower()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    if remove_emojis:
        df["review_text"] = df["review_text"].apply(strip_emojis)
        df["restaurant_name"] = df["restaurant_name"].apply(strip_emojis)

    before = len(df)
    df = df.drop_duplicates(subset=["restaurant_name", "review_text"])
    dupes = before - len(df)
    if dupes:
        print(f"Removed {dupes} duplicate reviews.")

    return df.reset_index(drop=True)


def main(input_path: str, output_path: str, remove_emojis: bool) -> None:
    df = pd.read_csv(input_path)
    df = clean(df, remove_emojis=remove_emojis)
    df.to_csv(output_path, index=False)
    print(f"Cleaned {len(df)} reviews → {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clean restaurant reviews CSV.")
    parser.add_argument("input", help="Input CSV path")
    parser.add_argument("output", help="Output CSV path")
    parser.add_argument("--remove-emojis", action="store_true", help="Strip emojis from text fields")
    args = parser.parse_args()

    main(args.input, args.output, args.remove_emojis)
