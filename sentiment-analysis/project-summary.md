# Customer Sentiment Analysis System — Project Summary

*Read this aloud when someone asks about your project. Short sentences, simple words.*

## What the project is (one line)

This system reads customer reviews and tells you if each review is Positive, Neutral, or Negative.

## The problem it solves

Shops and companies get hundreds of customer reviews every day. No one can read them all by hand. This system reads them automatically, sorts them by feeling, and shows the result on a dashboard — so a business can see at a glance if customers are happy or unhappy.

## How it works — 5 simple steps

1. **Review text goes in.** You type or send a customer review, like "The food was amazing and delivery was fast!"
2. **Cleaning with regex.** The system removes links, special characters, and extra spaces. Only useful words stay.
3. **Lemmatization.** Every word is reduced to its root form. "Running" becomes "run". "Better" becomes "good". This helps the model treat the same word as one word.
4. **TF-IDF turns text into numbers.** Computers cannot read words, only numbers. TF-IDF converts each review into numbers that show which words matter most.
5. **Logistic Regression predicts the feeling.** The model looks at the numbers and predicts Positive, Neutral, or Negative — with a confidence score, like "Positive, 60% sure". Every result is saved in a MySQL database, and the dashboard shows live charts.

## Technology used

- **Python** — the programming language
- **scikit-learn** — TF-IDF and the Logistic Regression model
- **Flask** — the API (the service that answers prediction requests in real time)
- **SQLAlchemy** — saves every prediction and confidence score into the database
- **MySQL** — the database (tested with SQLite on this machine — same code, one setting change)

## Results

- Tested on 73 reviews the model had **never seen before**: **87.67% correct**. This is the honest number — quote this one.
- On the training-style data it scored 100%, but that is only because the data was simple and repeated. Do not quote 100% as the real result.
- Best at Neutral (F1 0.93) and Negative (F1 0.91). Weakest at Positive (F1 0.76, recall 0.64) — reviews that mix praise with a complaint, like "delivery was late but the product is excellent", are the hardest case.

## What the demo shows

- Type any review into the API, and it returns the sentiment and confidence score in under a second.
- The BI dashboard shows total predictions, how many are Positive / Neutral / Negative, the average confidence, a bar chart, and a table of recent predictions — all loaded live from the database.

## Limitations (say these honestly if asked)

- The 360 training reviews are sample data I wrote for this project, not real customer data.
- MySQL was not live-tested here — there was no MySQL server on this machine. The code supports MySQL through SQLAlchemy, and it was tested on SQLite with the same tables. Switching is one setting: `DATABASE_URL`.
- The lemmatizer is a simple rule-based version, because the NLTK word list could not be downloaded on this machine. On a machine with internet, the same code uses the full NLTK lemmatizer automatically.

## Future work

- Train on more real customer reviews, especially mixed reviews (happy and unhappy in one review).
- Try a smarter model, like DistilBERT, once there is more data.
- Add a simple web page where anyone can paste a review and see the result without using curl.

## If someone asks... (6 likely questions)

**1. Why TF-IDF?**
Text must become numbers before a model can learn from it. TF-IDF is the standard, fast way to do that — it gives important words more weight.

**2. Why Logistic Regression?**
It is simple, fast, easy to explain, and a strong starting point. A simple model that works well beats a complex model you cannot explain.

**3. What is lemmatization?**
Reducing a word to its root form — "running" becomes "run" — so the model treats all forms of a word as the same word.

**4. Where is the data stored?**
In a MySQL database, through SQLAlchemy. One table, `PredictionLog`, stores the review text, the sentiment, the confidence score, and the time.

**5. How does the API work?**
You send a review to `POST /predict` as JSON. The API cleans it, runs the model, saves the result to the database, and returns the sentiment and confidence score.

**6. What would you improve?**
More real training data, especially mixed reviews, and then a DistilBERT model for better accuracy on tricky reviews.
