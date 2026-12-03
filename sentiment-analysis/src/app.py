"""Flask microservice for real-time customer sentiment inference.

Endpoints:
  POST /predict  {"text": "..."} -> {"sentiment", "confidence",
                                      "scores": {"positive","neutral","negative"}}
  GET  /health   -> {"status": "ok", "model_loaded": true}
  GET  /stats    -> {"total": N, "by_sentiment": {...}, "avg_confidence": x}
  GET  /recent   -> last 20 logged predictions
  GET  /         -> BI dashboard (vanilla JS + canvas charts, no CDN)

Every /predict call logs one row to the database (SQLite by default,
MySQL when DATABASE_URL is set). Model + vectorizer are loaded once
at startup from models/.
"""
import os
import sys
from pathlib import Path

import joblib
from flask import Flask, jsonify, render_template_string, request
from sqlalchemy import func

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from models import PredictionLog, get_engine, init_db  # noqa: E402
from preprocess import clean_text  # noqa: E402

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "sqlite:///" + str(BASE_DIR / "sentiment.db")
)

app = Flask(__name__)
engine = init_db(DATABASE_URL)
from sqlalchemy.orm import sessionmaker

Session = sessionmaker(bind=engine)

_vectorizer = None
_model = None


def load_model():
    global _vectorizer, _model
    if _vectorizer is None or _model is None:
        _vectorizer = joblib.load(BASE_DIR / "models" / "tfidf_vectorizer.joblib")
        _model = joblib.load(BASE_DIR / "models" / "sentiment_model.joblib")
    return _vectorizer, _model


# Warm up at import so first request is fast
load_model()

DASHBOARD_HTML = """
<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Customer Sentiment — BI Dashboard</title>
<style>
body{font-family:Arial,Helvetica,sans-serif;background:#0f172a;color:#e2e8f0;margin:0;padding:24px}
h1{color:#fbbf24;margin:0 0 4px} p.sub{color:#94a3b8;margin:0 0 20px}
.cards{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:20px}
.card{background:#1e293b;border-radius:12px;padding:16px 22px;min-width:150px}
.card b{font-size:28px;display:block}.card span{color:#94a3b8;font-size:13px}
.pos{color:#4ade80}.neg{color:#f87171}.neu{color:#facc15}
.panel{background:#1e293b;border-radius:12px;padding:18px;margin-bottom:20px}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{padding:8px;border-bottom:1px solid #334155;text-align:left}
th{color:#94a3b8}
</style></head><body>
<h1>Customer Sentiment Analysis — BI Dashboard</h1>
<p class="sub">Live predictions logged to the database (SQLite demo / MySQL in production)</p>
<div class="cards" id="cards"></div>
<div class="panel"><h3>Sentiment Split</h3><canvas id="chart" width="640" height="260"></canvas></div>
<div class="panel"><h3>Recent Predictions</h3><table id="recent"><tr><th>Time</th><th>Text</th><th>Sentiment</th><th>Confidence</th></tr></table></div>
<script>
async function load(){
  const s = await (await fetch('/stats')).json();
  const by = s.by_sentiment || {};
  document.getElementById('cards').innerHTML =
    '<div class="card"><b>'+s.total+'</b><span>Total predictions</span></div>'+
    '<div class="card"><b class="pos">'+(by.Positive||0)+'</b><span>Positive</span></div>'+
    '<div class="card"><b class="neu">'+(by.Neutral||0)+'</b><span>Neutral</span></div>'+
    '<div class="card"><b class="neg">'+(by.Negative||0)+'</b><span>Negative</span></div>'+
    '<div class="card"><b>'+(s.avg_confidence||0)+'</b><span>Avg confidence</span></div>';
  const c = document.getElementById('chart'), ctx = c.getContext('2d');
  const vals = [by.Positive||0, by.Neutral||0, by.Negative||0];
  const cols = ['#4ade80','#facc15','#f87171'];
  const max = Math.max(1, ...vals);
  ctx.clearRect(0,0,c.width,c.height);
  vals.forEach((v,i)=>{
    const h = v/max*180, x = 80+i*180, y = 220-h;
    ctx.fillStyle = cols[i]; ctx.fillRect(x,y,110,h);
    ctx.fillStyle = '#e2e8f0'; ctx.font = '16px Arial';
    ctx.fillText(v, x+45, y-8);
    ctx.fillText(['Positive','Neutral','Negative'][i], x+10, 245);
  });
  const r = await (await fetch('/recent')).json();
  const t = document.getElementById('recent');
  r.recent.forEach(row=>{
    const tr = document.createElement('tr');
    tr.innerHTML = '<td>'+(row.created_at||'').slice(0,19).replace('T',' ')+'</td><td>'+row.text.slice(0,80)+'</td><td>'+row.sentiment+'</td><td>'+row.confidence+'</td>';
    t.appendChild(tr);
  });
}
load();
</script></body></html>
"""


@app.route("/health")
def health():
    return jsonify({"status": "ok", "model_loaded": _model is not None})


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Provide JSON {\"text\": \"...\"}"}), 400
    vectorizer, model = load_model()
    cleaned = clean_text(text)
    if not cleaned:
        return jsonify({"error": "Text has no usable words after cleaning"}), 400
    X = vectorizer.transform([cleaned])
    proba = model.predict_proba(X)[0]
    classes = list(model.classes_)
    scores = {c.lower(): round(float(p), 4) for c, p in zip(classes, proba)}
    best_idx = int(proba.argmax())
    sentiment = classes[best_idx]
    confidence = float(proba[best_idx])

    session = Session()
    try:
        session.add(PredictionLog(text=text, sentiment=sentiment, confidence=confidence))
        session.commit()
    finally:
        session.close()

    return jsonify(
        {
            "sentiment": sentiment,
            "confidence": round(confidence, 4),
            "scores": scores,
        }
    )


@app.route("/stats")
def stats():
    session = Session()
    try:
        total = session.query(func.count(PredictionLog.id)).scalar() or 0
        rows = (
            session.query(PredictionLog.sentiment, func.count(PredictionLog.id))
            .group_by(PredictionLog.sentiment)
            .all()
        )
        avg = session.query(func.avg(PredictionLog.confidence)).scalar()
    finally:
        session.close()
    return jsonify(
        {
            "total": int(total),
            "by_sentiment": {s: int(n) for s, n in rows},
            "avg_confidence": round(float(avg), 4) if avg is not None else 0,
        }
    )


@app.route("/recent")
def recent():
    session = Session()
    try:
        rows = (
            session.query(PredictionLog)
            .order_by(PredictionLog.id.desc())
            .limit(20)
            .all()
        )
        out = [r.as_dict() for r in rows]
    finally:
        session.close()
    return jsonify({"recent": out})


@app.route("/")
def dashboard():
    return render_template_string(DASHBOARD_HTML)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
