import json
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, classification_report, confusion_matrix)
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC
from src.config import (MODEL_DIR, REPORT_DIR, MODEL_FILE, METRICS_FILE,
                        COMPARISON_FILE, RANDOM_STATE, TEST_SIZE)
from src.data_loader import load_dataset

def build_pipeline(classifier):
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True, strip_accents="unicode", ngram_range=(1, 2),
            min_df=2, max_features=30000, sublinear_tf=True)),
        ("classifier", classifier)
    ])

def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    df = load_dataset()
    x_train, x_test, y_train, y_test = train_test_split(
        df["message"], df["target"], test_size=TEST_SIZE,
        random_state=RANDOM_STATE, stratify=df["target"])

    candidates = {
        "Multinomial Naive Bayes": MultinomialNB(alpha=0.5),
        "Logistic Regression": LogisticRegression(
            max_iter=2000, class_weight="balanced", random_state=RANDOM_STATE),
        "Linear SVM": LinearSVC(
            class_weight="balanced", random_state=RANDOM_STATE, max_iter=5000)
    }
    results, fitted = [], {}
    for name, classifier in candidates.items():
        pipe = build_pipeline(classifier)
        pipe.fit(x_train, y_train)
        pred = pipe.predict(x_test)
        results.append({
            "model": name,
            "accuracy": round(accuracy_score(y_test, pred), 4),
            "spam_precision": round(precision_score(y_test, pred, zero_division=0), 4),
            "spam_recall": round(recall_score(y_test, pred, zero_division=0), 4),
            "spam_f1": round(f1_score(y_test, pred, zero_division=0), 4),
            "macro_f1": round(f1_score(y_test, pred, average="macro", zero_division=0), 4)
        })
        fitted[name] = pipe
        print(f"\\n{name}\\n")
        print(classification_report(y_test, pred, labels=[0, 1],
                                    target_names=["ham", "spam"], zero_division=0))
        print("Confusion matrix [true rows ham/spam, predicted columns ham/spam]:")
        print(confusion_matrix(y_test, pred, labels=[0, 1]))

    results.sort(key=lambda r: (r["spam_f1"], r["spam_recall"], r["macro_f1"]),
                  reverse=True)
    winner = results[0]["model"]
    joblib.dump(fitted[winner], MODEL_FILE)
    summary = {
        "dataset": "UCI SMS Spam Collection",
        "dataset_url": "https://archive.ics.uci.edu/dataset/228/sms+spam+collection",
        "cleaned_message_count": int(len(df)),
        "class_counts": {str(k): int(v) for k, v in df["label"].value_counts().items()},
        "training_rows": int(len(x_train)), "testing_rows": int(len(x_test)),
        "test_size": TEST_SIZE, "random_state": RANDOM_STATE,
        "selection_rule": "Highest spam-class F1, then spam recall, then macro F1",
        "selected_model": winner, "results": results
    }
    METRICS_FILE.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    pd.DataFrame(results).to_csv(COMPARISON_FILE, index=False)
    print(pd.DataFrame(results).to_string(index=False))
    print(f"Selected model: {winner}")
    print(f"Saved pipeline: {MODEL_FILE}")

if __name__ == "__main__":
    main()
