import pandas as pd
from sklearn.model_selection import train_test_split
from src.config import REPORT_DIR, RANDOM_STATE, TEST_SIZE
from src.data_loader import load_dataset

def main():
    df = load_dataset()
    train_df, test_df = train_test_split(
        df, test_size=TEST_SIZE, random_state=RANDOM_STATE,
        stratify=df["target"])
    summary = pd.DataFrame([
        ["Dataset", "UCI SMS Spam Collection"],
        ["Rows after cleaning", len(df)],
        ["Training rows", len(train_df)],
        ["Testing rows", len(test_df)],
        ["Split", "80% training / 20% testing"],
        ["Random state", RANDOM_STATE],
        ["Label mapping", "ham=0, spam=1"],
        ["Source", "https://archive.ics.uci.edu/dataset/228/sms+spam+collection"]
    ], columns=["Field","Value"])
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    output = REPORT_DIR / "ScamLens_Dataset_Training_Testing.xlsx"
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="Summary", index=False)
        df[["label","message","target"]].to_excel(writer, sheet_name="Full_Dataset", index=False)
        train_df[["label","message","target"]].to_excel(writer, sheet_name="Training_Data", index=False)
        test_df[["label","message","target"]].to_excel(writer, sheet_name="Testing_Data", index=False)
        for ws in writer.book.worksheets:
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for col in ws.columns:
                width = min(max(max(len(str(c.value or "")) for c in col)+2, 14), 65)
                ws.column_dimensions[col[0].column_letter].width = width
    print(f"Excel workbook created: {output}")
    print(f"Full dataset: {len(df)} | Training: {len(train_df)} | Testing: {len(test_df)}")

if __name__ == "__main__":
    main()
