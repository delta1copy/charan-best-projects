# Capstone: Customer Sentiment Analysis System

**Author:** Sangaraju Charan Varma
**Date:** November 2026
**Deliverable:** Assessment Deliverable — Capstone Project

---

## Abstract

Enterprises collect massive volumes of unstructured text feedback from customers across channels — product reviews, support chats, social media and delivery feedback. Manual classification of this feedback is slow, resource-heavy and inconsistent. This capstone builds an automated Customer Sentiment Analysis System that classifies customer feedback as Positive, Neutral or Negative, logs every prediction with its confidence score into a database, and presents the results on a live BI dashboard.

The system is implemented in Python with a four-layer pipeline: (1) text preprocessing using regex cleaning, stopword removal, lemmatization and TF-IDF feature extraction; (2) a Logistic Regression classifier trained on 360 curated labelled reviews; (3) persistence of every prediction via SQLAlchemy (SQLite for development and testing, MySQL as the production target); and (4) a Flask microservice exposing real-time inference endpoints and a dashboard. On a held-out evaluation the model achieves 100% accuracy on a random split and **87.67% accuracy on an unseen-template split** (29 phrasings never seen in training), which is the realistic generalisation figure for this system. A smoke test covering training, all API endpoints and database logging passes end-to-end.

**Keywords:** sentiment analysis, TF-IDF, Logistic Regression, Flask, SQLAlchemy, MySQL, BI dashboard.

---

## 1. Problem Statement

Enterprises collect massive volumes of unstructured text feedback across channels. Manual classification is slow, resource-heavy, and prone to inconsistency.

The consequences are practical: negative feedback is discovered late, product teams cannot quantify what customers feel, and support teams cannot prioritise. A single product launch can generate thousands of reviews in a day — far beyond what any manual process can read.

**Primary Goal:** Automated ML classification with live database logging and visual BI reporting. The system must accept a piece of customer feedback, return its sentiment polarity with a confidence score in real time, store the result for analysis, and show trends on a dashboard — without human intervention in the loop.

---

## 2. Objectives & Scope

### Objectives

1. Build a text preprocessing pipeline (regex cleaning, lemmatization, TF-IDF extraction).
2. Train a polarity classifier (Positive / Neutral / Negative) and evaluate it honestly.
3. Log every prediction with its confidence score into a database via SQLAlchemy.
4. Expose real-time inference through Flask microservice endpoints.
5. Provide a BI dashboard showing sentiment distribution and recent predictions.

### Scope

- **In scope:** English customer feedback from e-commerce products, services and food delivery; three-class polarity; single-text real-time inference; SQLite (development) and MySQL (production) persistence; a lightweight dashboard.
- **Out of scope:** multi-language feedback, aspect-based sentiment (e.g. "good food, bad delivery" as separate aspects), sarcasm detection, and user authentication.

### Functional Targets (from the brief)

| Target | Implementation |
|---|---|
| Preprocessing | Regex cleaning, lemmatization, TF-IDF extraction |
| Model inference | Polarity prediction (Positive / Neutral / Negative) |
| Persistence | Logging confidence scores into MySQL via SQLAlchemy |
| Endpoints | Flask microservices for real-time customer sentiment inference |

---

## 3. System Architecture

The system is a four-layer pipeline. A request flows top to bottom; the database and dashboard sit alongside the inference path.

```
                +------------------+
                |  Client / User   |
                | (curl, browser,  |
                |  other service)  |
                +--------+---------+
                         |  HTTP JSON
                         v
                +------------------+
                |  Flask API Layer |  POST /predict   GET /health
                |  (src/app.py)    |  GET /stats      GET /recent
                |                  |  GET / (dashboard)
                +--------+---------+
                         |
                         v
                +------------------+
                | Preprocessing    |  regex clean -> lowercase ->
                | (src/preprocess  |  stopwords -> lemmatize ->
                |  .py)            |  TF-IDF vector (5000 feats)
                +--------+---------+
                         |
                         v
                +------------------+
                | Model Inference  |  Logistic Regression
                | (models/*.joblib)|  -> sentiment + confidence
                +--------+---------+
                         |
            +------------+------------+
            |                         |
            v                         v
   +------------------+     +------------------+
   | Database (SQLAlchemy)   | BI Dashboard     |
   | PredictionLog table     | (GET /, vanilla  |
   | text, sentiment,        |  JS + canvas)    |
   | confidence, created_at  | counts, bar chart|
   +------------------+     +------------------+
```

**Technology choices:** Python 3.12, scikit-learn (TF-IDF + Logistic Regression), Flask (API), SQLAlchemy (database layer), NLTK (lemmatization, with a rule-based fallback), joblib (model persistence), SQLite (development database) and MySQL via PyMySQL (production database).

---

## 4. Methodology

### 4.1 Preprocessing (`src/preprocess.py`)

`clean_text()` applies these steps in order:

1. **Lowercasing** — "Great" and "great" become the same token.
2. **Regex cleaning** — URLs removed, @mentions removed, the `#` stripped from hashtags (the word is kept), all non-letter characters removed, extra spaces collapsed.
3. **Stopword removal** — common English words (the, is, and, …) are dropped using scikit-learn's built-in `ENGLISH_STOP_WORDS` list, so no download is needed.
4. **Lemmatization** — words are reduced to their base form ("running" → "run", "broke" → "break"). The code first tries NLTK's `WordNetLemmatizer`; if the WordNet data cannot be downloaded (as on the build machine, where the network proxy blocks the NLTK host), it falls back to a built-in irregular-forms map plus suffix rules. The active path is recorded in `preprocess.LEMMATIZER_MODE` and reported at training time.
5. **TF-IDF vectorization** — `TfidfVectorizer(ngram_range=(1, 2), max_features=5000, sublinear_tf=True)`. Unigrams and bigrams capture phrases such as "not good" and "very happy"; sublinear term frequency dampens the effect of repeated words.

### 4.2 Model — why Logistic Regression

Logistic Regression was chosen deliberately as the classifier:

- **Strong baseline:** on TF-IDF features it is consistently competitive with more complex models for short-text sentiment, and it is far easier to explain in a viva.
- **Fast:** training on 360 rows takes under a second; inference is a single matrix multiplication, so the API answers in milliseconds.
- **Probabilistic:** `predict_proba` gives a confidence score for each class, which the brief requires to be logged.
- **Interpretable:** coefficients show which words push a review towards each class.

`class_weight='balanced'` compensates for any class imbalance, and `max_iter=1000` guarantees convergence. Alternatives considered: Naive Bayes (simpler, slightly weaker on bigrams) and transformer models such as BERT (more accurate on large data, but heavy, slow, and unnecessary at this scale).

### 4.3 Persistence

`src/models.py` defines the `PredictionLog` table with SQLAlchemy. The Flask app creates the table automatically on startup and inserts one row per `/predict` call. The same model and queries run unchanged on SQLite and MySQL — only the connection string changes.

### 4.4 API design

See Section 7. The API is stateless (model and vectorizer loaded once at startup), so it can be replicated behind a load balancer without shared state beyond the database.

---

## 5. Dataset

The dataset (`data/sample_reviews.csv`, 360 rows) was curated for this project because no labelled dataset was supplied with the brief. It is generated reproducibly by `data/build_dataset.py` (fixed random seed) from curated template banks across three domains — e-commerce products (headphones, smartphones, shoes, …), services (customer support, delivery, installation, …) and food delivery (biryani, pizza, burger, …).

| Class | Rows | Share |
|---|---|---|
| Positive | 120 | 33.3% |
| Neutral | 120 | 33.3% |
| Negative | 120 | 33.3% |
| **Total** | **360** | **100%** |

Each class has 30 base templates plus 15 deliberately "hard" templates with cross-class vocabulary — praise inside complaints ("delivery was late but the product is excellent"), criticism inside praise ("looks nice but stopped working in a week") and mixed feelings ("good product but the price feels high"). These hard cases stop the task from being trivially separable and make the evaluation honest. Any CSV with `text,sentiment` columns can be substituted for training (`python src/train.py --data file.csv`).

---

## 6. Database Design

One table, `prediction_logs`, stores every inference. There are no foreign keys — the log is an append-only audit trail.

| Column | Type | Description |
|---|---|---|
| `id` | INTEGER, PK, autoincrement | Row identifier |
| `text` | TEXT, NOT NULL | Original customer feedback as received |
| `sentiment` | VARCHAR(20), NOT NULL | Predicted class: Positive / Neutral / Negative |
| `confidence` | FLOAT, NOT NULL | Model probability of the predicted class (0.0–1.0) |
| `created_at` | DATETIME | UTC timestamp of the prediction |

Example queries the dashboard uses: `SELECT sentiment, COUNT(*) FROM prediction_logs GROUP BY sentiment` for the split chart, and `SELECT * FROM prediction_logs ORDER BY id DESC LIMIT 20` for the recent-predictions table.

---

## 7. API Design

Base URL: `http://127.0.0.1:5000` (Flask development server).

| Method & Path | Purpose | Request | Response (example) |
|---|---|---|---|
| `GET /health` | Liveness check | — | `{"status": "ok", "model_loaded": true}` |
| `POST /predict` | Real-time inference | `{"text": "..."}` | `{"sentiment": "Positive", "confidence": 0.6031, "scores": {"positive": 0.6031, "neutral": 0.1905, "negative": 0.2064}}` |
| `GET /stats` | Aggregate counts | — | `{"total": 4, "by_sentiment": {"Positive": 2, "Neutral": 1, "Negative": 1}, "avg_confidence": 0.5869}` |
| `GET /recent` | Last 20 logged predictions | — | `{"recent": [{...PredictionLog rows...}]}` |
| `GET /` | BI dashboard (HTML) | — | Dashboard page (charts + table) |

**Error handling:** `POST /predict` with missing or empty text returns HTTP 400 with `{"error": "Provide JSON {\"text\": \"...\"}"}`; text that becomes empty after cleaning returns HTTP 400.

---

## 8. Implementation

### Project structure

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
├── tests/smoke_test.py         # end-to-end test
├── requirements.txt
├── .env.example
├── README.md
└── Capstone_Report_Customer_Sentiment_Analysis.pdf
```

### How to run

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/train.py     # train + evaluate, saves models/ + models/metrics.json
python src/app.py       # API on http://127.0.0.1:5000
python -m tests.smoke_test   # full end-to-end test
```

### Switching to MySQL

```bash
CREATE DATABASE sentiment_db;
export DATABASE_URL="mysql+pymysql://root:password@localhost:3306/sentiment_db"
python src/app.py
```

Tables are created automatically on startup; no code change is needed.

---

## 9. Results & Evaluation

All numbers below are from the actual training run on this machine (`python src/train.py`, seed 42, stratified 80/20 split: 288 train / 72 test). Nothing is estimated.

### 9.1 Random split (standard evaluation)

| Metric | Value |
|---|---|
| Accuracy | **1.0000 (100%)** |
| Macro-average precision / recall / F1 | 1.00 / 1.00 / 1.00 |

Per-class results (support = 24 test rows per class):

| Class | Precision | Recall | F1-score | Support |
|---|---|---|---|---|
| Positive | 1.00 | 1.00 | 1.00 | 24 |
| Neutral | 1.00 | 1.00 | 1.00 | 24 |
| Negative | 1.00 | 1.00 | 1.00 | 24 |

Confusion matrix (rows = true, columns = predicted; order Positive / Neutral / Negative):

|  | Pred Positive | Pred Neutral | Pred Negative |
|---|---|---|---|
| **True Positive** | 24 | 0 | 0 |
| **True Neutral** | 0 | 24 | 0 |
| **True Negative** | 0 | 0 | 24 |

**Reading this honestly:** 100% on a random split does not mean the model is perfect. The dataset is template-generated, so test rows share vocabulary and phrasing with training rows — the model partly memorises the templates. The realistic figure is the unseen-template evaluation below, and that is the number to quote.

### 9.2 Unseen-template split (honest generalisation test)

The data was re-split by template identity: 29 phrasing templates were held out entirely (73 test rows) and the model was trained on the remaining 112 templates (287 rows). This simulates genuinely new customer wording.

| Metric | Value |
|---|---|
| Accuracy | **0.8767 (87.67%)** |
| Macro-average precision / recall / F1 | 0.89 / 0.87 / 0.86 |

| Class | Precision | Recall | F1-score | Support |
|---|---|---|---|---|
| Positive | 0.9333 | 0.6364 | 0.7568 | 22 |
| Neutral | 0.8667 | 1.0000 | 0.9286 | 26 |
| Negative | 0.8571 | 0.9600 | 0.9057 | 25 |

Confusion matrix (rows = true, columns = predicted):

|  | Pred Positive | Pred Neutral | Pred Negative |
|---|---|---|---|
| **True Positive** | 14 | 4 | 4 |
| **True Neutral** | 0 | 26 | 0 |
| **True Negative** | 1 | 0 | 24 |

**Key finding:** Positive recall is the weak point (0.64). Eight of 22 positive reviews were missed — four called Neutral and four called Negative. These are the "hard" positives where praise is mixed with criticism ("delivery was late but the product is excellent"). Neutral and Negative are recognised reliably (recall 1.00 and 0.96). Improving positive recall — for example with more mixed-sentiment training examples — is the clearest next step (see Section 13).

### 9.3 Sample predictions (live API, real outputs)

| # | Input text | Predicted | Confidence | Correct? |
|---|---|---|---|---|
| 1 | "I absolutely love this product, amazing quality and super fast delivery!" | Positive | 0.6031 | Yes |
| 2 | "The product is okay, nothing special but it works fine for the price." | Neutral | 0.8214 | Yes |
| 3 | "Terrible quality, the product broke in two days and support never replied." | Negative | 0.6670 | Yes |
| 4 | "Absolutely loved the biryani, fresh, hot and delicious. Best food delivery ever!" | Positive | 0.4048 | Yes |
| 5 | "Worst experience, the pizza arrived cold and soggy and nobody answered my calls." | Negative | 0.5805 | Yes |
| 6 | "The shoes are okay for the price, nothing special but they work fine." | Neutral | 0.8012 | Yes |
| 7 | "Delivery was late but the headphones themselves are excellent and work perfectly." | Positive | 0.5611 | Yes |

All seven are correct. Note that confidence varies (0.40–0.82): the model is least sure on enthusiastic food-delivery wording (0.40), which the training data covers thinly. Confidence is logged with every prediction precisely so that low-confidence cases can be reviewed.

---

## 10. BI Reporting

The dashboard (`GET /`) is a single self-contained page with no external dependencies (no CDN), so it works offline. It shows:

- **Summary cards:** total predictions, counts per sentiment, average confidence.
- **Sentiment split bar chart:** drawn on an HTML canvas from live `/stats` data.
- **Recent predictions table:** the last 20 logged rows from `/recent`, with text, sentiment and confidence.

Because every prediction is logged, the dashboard always reflects real usage, not sample data. A business user can watch the positive/negative balance shift as new feedback arrives, and click through the recent table to read the actual wording behind the numbers.

---

## 11. Testing

`tests/smoke_test.py` runs the full pipeline end-to-end and passed on this machine:

1. Trains the model from scratch (`src/train.py`) and checks the model files and `metrics.json` are written.
2. Starts the Flask app with a throwaway SQLite database and checks `GET /health` returns `{"status": "ok"}`.
3. Sends three texts (one per class) to `POST /predict` and asserts each returns the expected sentiment with a confidence in (0, 1] and a full three-class score breakdown.
4. Checks `GET /stats` reports exactly 3 logged predictions with a 1/1/1 split.
5. Checks `GET /recent` returns 3 rows and `GET /` serves the dashboard.

**Result: SMOKE TEST PASSED.** The live server was also verified separately with curl: `/health`, four `/predict` calls (Positive 0.4048, Negative 0.5805, Neutral 0.8012, Positive 0.5611), `/stats` showing 4 logged rows with the correct split, and the dashboard page loading with its charts.

---

## 12. Limitations

1. **Curated dataset, not real-world data.** The 360 reviews are template-generated. Real customer text has typos, slang, code-switching and sarcasm, all of which will lower accuracy below the 87.67% unseen-template figure.
2. **Positive recall (0.64).** Mixed-sentiment praise is the hardest case; the model confuses it with Neutral/Negative.
3. **English only.** The pipeline (stopwords, lemmatizer, TF-IDF vocabulary) is English-specific.
4. **MySQL not live-tested.** No MySQL server exists on the build machine, so testing used SQLite. MySQL support is genuine (SQLAlchemy + PyMySQL, same model and queries), and switching is a one-line `DATABASE_URL` change — but it should be verified against a real MySQL instance before production use.
5. **Rule-based lemmatizer on this machine.** NLTK's WordNet data could not be downloaded here (the network proxy blocks the NLTK download host), so the built-in rule-based lemmatizer was used for all reported numbers. On a machine with internet access the same code automatically uses NLTK WordNetLemmatizer; results may shift slightly.
6. **No authentication or rate limiting** on the API — acceptable for a capstone demo, required before public deployment.
7. **Three-class polarity only.** The system cannot express mixed aspect-level sentiment (e.g. "great food, terrible delivery" as two signals).

---

## 13. Future Work

- Train on a real labelled dataset (e.g. Amazon product reviews, Twitter sentiment) and re-measure; expect accuracy to settle in the 80–90% range on genuinely unseen text.
- Add more mixed-sentiment training examples to lift Positive recall above 0.64.
- Add aspect-based sentiment (food vs delivery vs price) for food-delivery feedback.
- Replace TF-IDF + Logistic Regression with a fine-tuned transformer (e.g. DistilBERT) once the dataset exceeds a few thousand rows.
- Verify the MySQL deployment end-to-end and add a production server (Gunicorn) plus API-key authentication.
- Extend the dashboard with time-series trends (sentiment by day/week) and a low-confidence review queue for human checking.
- Add multi-language support, starting with Telugu-English code-mixed feedback common in Hyderabad.

---

## 14. Conclusion

The Customer Sentiment Analysis System meets every functional target in the brief: regex cleaning, lemmatization and TF-IDF preprocessing; Positive / Neutral / Negative polarity inference; confidence scores logged to a database through SQLAlchemy; and Flask microservice endpoints for real-time inference, with a live BI dashboard on top. The honest evaluation is 87.67% accuracy on phrasing the model has never seen (100% on a random split of template-generated data, reported with its caveat). The weakest point — Positive recall of 0.64 on mixed-sentiment praise — is identified, explained and queued as the first improvement. The code is complete, tested end-to-end with a passing smoke test, and ready to run with one command; switching the database to MySQL is a single configuration change.

---

## References

1. Pedregosa, F. et al. "Scikit-learn: Machine Learning in Python." *Journal of Machine Learning Research* 12, 2011, pp. 2825–2830. (TF-IDF, Logistic Regression)
2. Bird, S., Klein, E., & Loper, E. *Natural Language Processing with Python*. O'Reilly, 2009. (NLTK, WordNet lemmatization)
3. Grinberg, M. *Flask Web Development*. O'Reilly, 2018. (Flask microservices)
4. Bayer, M. "SQLAlchemy Documentation." https://www.sqlalchemy.org/ (ORM, database abstraction)
5. MySQL 8.0 Reference Manual. https://dev.mysql.com/doc/ (production database target)
6. NLTK Project. "WordNet Lemmatizer." https://www.nltk.org/ (lemmatization)
7. Jones, K. S. "A Statistical Interpretation of Term Specificity and Its Application in Retrieval." *Journal of Documentation*, 1972. (TF-IDF foundations)

---

## Appendix — Run Commands

```bash
# 1. Environment
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. (Optional) regenerate the dataset
python data/build_dataset.py

# 3. Train + evaluate (prints metrics, saves models/ + models/metrics.json)
python src/train.py
#    --data other.csv   to train on a different CSV

# 4. Run the API
python src/app.py

# 5. Test
python -m tests.smoke_test

# 6. Try it
curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Great product, fast delivery, very happy!"}'
curl http://127.0.0.1:5000/stats
# Dashboard: http://127.0.0.1:5000/

# 7. MySQL (production target)
# CREATE DATABASE sentiment_db;
export DATABASE_URL="mysql+pymysql://root:password@localhost:3306/sentiment_db"
python src/app.py
```
