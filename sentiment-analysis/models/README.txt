DO NOT OPEN THE .joblib FILES IN VS CODE / NOTEPAD
--------------------------------------------------
These .joblib files are the trained machine learning models
(sentiment_model.joblib and tfidf_vectorizer.joblib).

They are BINARY files — like a photo or a video file. They are NOT
text, so VS Code shows strange symbols when you open them.
That is NORMAL. The files are NOT corrupted and NOT broken.

Only the Python code opens them:
    model = joblib.load("models/sentiment_model.joblib")

Files you SHOULD open:
  - README.md (how to run the project)
  - Capstone_Report_Customer_Sentiment_Analysis.pdf (the report)
  - demo-cheat-sheet.md (2-minute demo guide)
  - src/*.py (the Python code — these are normal text files)
