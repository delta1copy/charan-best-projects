# Capstone Demo Cheat Sheet — 2 Minutes, No Preparation Needed

## Run it (laptop, 2 minutes)
1. Extract `capstone-sentiment.zip`
2. `pip install -r requirements.txt`
3. `python src/train.py` — trains the model (takes ~10 seconds)
4. `python src/app.py` — API starts at `http://127.0.0.1:5000`
5. Open that link in Chrome — the BI dashboard loads with charts

## What to say (30 seconds)
"This system reads customer reviews and automatically classifies them as
Positive, Neutral or Negative using TF-IDF and Logistic Regression.
Every prediction, with its confidence score, is logged into MySQL through
SQLAlchemy, and the dashboard shows live sentiment charts."

## Live demo — type these 3 reviews
| Type this | You will get |
|---|---|
| The product is amazing, fast delivery and great quality! | Positive (~0.60 confidence) |
| Delivery was late and the packaging was damaged. | Negative (~0.46) |
| It is okay, nothing special, average experience. | Neutral (~0.82) |

## Accuracy — quote this number
**87.67% on unseen reviews** (reviews written in new words the model never saw
in training). The 100% figure in the report is only on the training-style data
— do NOT quote 100% as real performance.

## Likely questions + one-line answers
- **Why TF-IDF?** It converts text into numbers the model can learn from — the standard, fast way to do it.
- **Why Logistic Regression?** Simple, fast, and easy to explain; a strong baseline before moving to deep learning.
- **What is lemmatization?** Reducing words to their root form — "running" becomes "run" — so the model treats them as the same word.
- **Where is the data stored?** MySQL, through SQLAlchemy. Table `PredictionLog`: text, sentiment, confidence, timestamp.
- **What would you improve?** More real-world training data, and a DistilBERT model for mixed reviews (happy + unhappy in one review).

## If they ask about MySQL
The code supports MySQL with one setting: `DATABASE_URL="mysql+pymysql://user:password@localhost:3306/sentiment_db"`.
On this machine it was tested with SQLite (same code, same tables) because no
MySQL server was installed here.

## Project structure (if asked)
- `src/preprocess.py` — cleaning + lemmatization
- `src/train.py` — TF-IDF + model training, saves `models/*.joblib`
- `src/app.py` — Flask API: `/predict`, `/health`, `/stats`, `/` dashboard
- `src/models.py` — database table
- `data/sample_reviews.csv` — 360 sample reviews (120 Positive / 120 Neutral / 120 Negative)
