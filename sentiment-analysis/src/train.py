"""Train the sentiment classifier.

TF-IDF (1-2 grams, max 5000 features, sublinear TF) +
Logistic Regression (balanced classes). Stratified 80/20 split.
Saves the vectorizer + model to models/ and metrics to
models/metrics.json (accuracy, per-class precision/recall/F1,
confusion matrix).
"""
import argparse
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import GroupShuffleSplit, train_test_split

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))
sys.path.insert(0, str(BASE_DIR / "data"))

from preprocess import LEMMATIZER_MODE, clean_text  # noqa: E402
from build_dataset import FOODS, PRODUCTS, SERVICES  # noqa: E402

LABELS = ["Positive", "Neutral", "Negative"]
_ITEMS = sorted(PRODUCTS + SERVICES + FOODS, key=len, reverse=True)


def template_signature(text: str) -> str:
    """Replace the product/service noun slot with {item} so rows built
    from the same template share one signature. Used for the
    unseen-template (generalization) split."""
    low = text.lower()
    for item in _ITEMS:
        if item in low:
            return low.replace(item, "{item}", 1)
    return low


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(BASE_DIR / "data" / "sample_reviews.csv"))
    args = ap.parse_args()

    df = pd.read_csv(args.data)
    assert {"text", "sentiment"}.issubset(df.columns), "CSV needs text,sentiment columns"
    df = df.dropna(subset=["text", "sentiment"])
    print(f"Dataset: {len(df)} rows | class counts: {df['sentiment'].value_counts().to_dict()}")
    print(f"Lemmatizer: {LEMMATIZER_MODE}")

    X = df["text"].astype(str).map(clean_text)
    y = df["sentiment"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"Train: {len(X_train)} | Test: {len(X_test)}")

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2), max_features=5000, sublinear_tf=True
    )
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    model = LogisticRegression(class_weight="balanced", max_iter=1000)
    model.fit(X_train_vec, y_train)

    y_pred = model.predict(X_test_vec)
    acc = accuracy_score(y_test, y_pred)
    report = classification_report(
        y_test, y_pred, labels=LABELS, output_dict=True, zero_division=0
    )
    cm = confusion_matrix(y_test, y_pred, labels=LABELS)

    print(f"\nAccuracy: {acc:.4f}")
    print(classification_report(y_test, y_pred, labels=LABELS, zero_division=0))
    print("Confusion matrix (rows=true, cols=pred, order Positive/Neutral/Negative):")
    print(cm)

    # --- Evaluation B: unseen-template split (honest generalization) ---
    # Group rows by template signature; test on templates never seen in
    # training. Template-generated data is easy to memorize, so this is
    # the realistic number to quote.
    groups = df["text"].astype(str).map(template_signature)
    gss = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=42)
    tr_idx, te_idx = next(gss.split(X, y, groups=groups))
    X_tr, X_te = X.iloc[tr_idx], X.iloc[te_idx]
    y_tr, y_te = y.iloc[tr_idx], y.iloc[te_idx]
    vec_b = TfidfVectorizer(ngram_range=(1, 2), max_features=5000, sublinear_tf=True)
    model_b = LogisticRegression(class_weight="balanced", max_iter=1000)
    model_b.fit(vec_b.fit_transform(X_tr), y_tr)
    y_pred_b = model_b.predict(vec_b.transform(X_te))
    acc_b = accuracy_score(y_te, y_pred_b)
    report_b = classification_report(
        y_te, y_pred_b, labels=LABELS, output_dict=True, zero_division=0
    )
    cm_b = confusion_matrix(y_te, y_pred_b, labels=LABELS)
    print(f"\nUnseen-template split: train={len(X_tr)} test={len(X_te)} "
          f"templates train={groups.iloc[tr_idx].nunique()} test={groups.iloc[te_idx].nunique()}")
    print(f"Unseen-template accuracy: {acc_b:.4f}")
    print(classification_report(y_te, y_pred_b, labels=LABELS, zero_division=0))
    print("Unseen-template confusion matrix:")
    print(cm_b)

    models_dir = BASE_DIR / "models"
    models_dir.mkdir(exist_ok=True)
    joblib.dump(vectorizer, models_dir / "tfidf_vectorizer.joblib")
    joblib.dump(model, models_dir / "sentiment_model.joblib")

    metrics = {
        "accuracy": round(float(acc), 4),
        "lemmatizer": LEMMATIZER_MODE,
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "labels": LABELS,
        "per_class": {
            lab: {
                "precision": round(float(report[lab]["precision"]), 4),
                "recall": round(float(report[lab]["recall"]), 4),
                "f1": round(float(report[lab]["f1-score"]), 4),
                "support": int(report[lab]["support"]),
            }
            for lab in LABELS
        },
        "confusion_matrix": cm.tolist(),
        "unseen_template_eval": {
            "accuracy": round(float(acc_b), 4),
            "n_train": int(len(X_tr)),
            "n_test": int(len(X_te)),
            "per_class": {
                lab: {
                    "precision": round(float(report_b[lab]["precision"]), 4),
                    "recall": round(float(report_b[lab]["recall"]), 4),
                    "f1": round(float(report_b[lab]["f1-score"]), 4),
                    "support": int(report_b[lab]["support"]),
                }
                for lab in LABELS
            },
            "confusion_matrix": cm_b.tolist(),
        },
    }
    with open(models_dir / "metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)
    print("Saved: models/tfidf_vectorizer.joblib, models/sentiment_model.joblib, models/metrics.json")


if __name__ == "__main__":
    main()
