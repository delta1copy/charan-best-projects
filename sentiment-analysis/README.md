# Customer Sentiment Analysis System — Capstone Project

Automated ML classification of customer feedback (Positive / Neutral /
Negative) with live database logging and a visual BI dashboard.

**Author:** Sangaraju Charan Varma — November 2026

## What it does

1. **Preprocessing** — regex cleaning (URLs, @mentions, hashtags),
   lowercasing, stopword removal, lemmatization.
2. **Model** — TF-IDF (1–2 grams, 5000 features, sublinear TF) +
   Logistic Regression (balanced classes).
3. **Persistence** — every prediction is logged to a database via
   SQLAlchemy (SQLite by default, MySQL with one config change).
4. **API** — Flask microservice: `POST /predict`, `GET /health`,
   `GET /stats`, `GET /recent`, and a BI dashboard at `GET /`.

## Results (real, from `python src/train.py`)

| Evaluation | Accuracy | Notes |
|---|---|---|
| Random 80/20 split (72 test rows) | **100.00%** | Template-based data is easy to memorise |
| Unseen-template split (73 test rows, 29 unseen phrasings) | **87.67%** | Realistic generalisation figure — quote this one |

Unseen-template per-class F1: Positive 0.757, Neutral 0.929,
Negative 0.906. Positive recall is the weak point (0.64) — praise
mixed with criticism ("delivery was late but the product is
excellent") is the hardest case. Full tables: `models/metrics.json`
and Section 9 of the report.

## Project structure

```
capstone-sentiment/
├── data/
│   ├── sample_reviews.csv      # 360 labelled reviews (120/class)
│   └── build_dataset.py        # regenerates the CSV (seeded, reproducible)
├── src/
│   ├── preprocess.py           # clean_text(): regex + stopwords + lemmatize
│   ├── train.py                # TF-IDF + Logistic Regression, saves metrics
│   ├── models.py               # SQLAlchemy PredictionLog model
│   └── app.py                  # Flask API + BI dashboard
├── models/
│   ├── sentiment_model.joblib
│   ├── tfidf_vectorizer.joblib
│   └── metrics.json
├── tests/smoke_test.py         # trains + hits every endpoint + checks DB logging
├── requirements.txt
├── .env.example
├── README.md
└── Capstone_Report_Customer_Sentiment_Analysis.pdf
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Train

```bash
python src/train.py
# Dataset: 360 rows | Train: 288 | Test: 72
# Prints accuracy, per-class precision/recall/F1 and confusion matrix.
# Saves models/*.joblib and models/metrics.json

# Train on your own CSV (must have text,sentiment columns):
python src/train.py --data path/to/your_reviews.csv
```

## Run the API

```bash
python src/app.py
# Running on http://127.0.0.1:5000
```

## Try it (curl)

```bash
curl http://127.0.0.1:5000/health
# {"model_loaded": true, "status": "ok"}

curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Absolutely loved the biryani, fresh and delicious!"}'
# {"confidence": 0.4048, "scores": {"negative": 0.2164, "neutral": 0.3788,
#  "positive": 0.4048}, "sentiment": "Positive"}

curl http://127.0.0.1:5000/stats
# {"avg_confidence": 0.5869, "by_sentiment": {"Negative": 1, "Neutral": 1,
#  "Positive": 2}, "total": 4}

# BI dashboard (charts + recent predictions table):
open http://127.0.0.1:5000/
```

## Test

```bash
python -m tests.smoke_test
# Trains the model, predicts 3 texts (one per class), hits /predict,
# /health, /stats, /recent and the dashboard via the Flask test client,
# and asserts each prediction was logged to the database.
```

## Switch to MySQL (the spec target)

```bash
# 1. Create the database:
#    CREATE DATABASE sentiment_db;
# 2. Set the connection string (or copy .env.example to .env):
export DATABASE_URL="mysql+pymysql://root:password@localhost:3306/sentiment_db"
# 3. Run the app — tables are created automatically on startup.
python src/app.py
```

## Honest notes

- **Tested on SQLite.** No MySQL server exists on this machine, so
  MySQL was not live-tested. The code genuinely supports it through
  SQLAlchemy + PyMySQL — switching is a one-line `DATABASE_URL`
  change (see above). Verified: the same `PredictionLog` model and
  queries run unchanged on both engines.
- **Lemmatizer:** NLTK WordNet data could not be downloaded on this
  machine (network proxy blocks the NLTK download host), so
  `src/preprocess.py` uses its built-in rule-based lemmatizer
  (irregular-forms map + suffix rules). On a machine with internet,
  the same file automatically uses NLTK WordNetLemmatizer instead —
  `preprocess.LEMMATIZER_MODE` reports which path is active.
- **Dataset:** the 360 reviews are curated and template-generated
  (see `data/build_dataset.py`), not real customer data. That is why
  the random-split accuracy is 100% — quote the 87.67%
  unseen-template figure for real-world expectations.
