import pandas as pd
from src.config import DATA_FILE

def load_dataset():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}. Run: python -m src.download_dataset"
        )
    df = pd.read_csv(DATA_FILE, sep="\t", header=None,
                     names=["label", "message"], encoding="utf-8",
                     on_bad_lines="skip")
    df = df.dropna(subset=["label", "message"]).copy()
    df["label"] = df["label"].astype(str).str.strip().str.lower()
    df["message"] = df["message"].astype(str).str.strip()
    df = df[df["label"].isin(["ham", "spam"])]
    df = df[df["message"].str.len() > 0]
    df = df.drop_duplicates(subset=["message"]).reset_index(drop=True)
    df["target"] = df["label"].map({"ham": 0, "spam": 1}).astype(int)
    if df["target"].nunique() != 2:
        raise ValueError("Dataset must contain both ham and spam examples.")
    return df
