"""Smoke test: train, predict 3 sample texts (one per class),
hit /predict, /health, /stats via the Flask test client and assert
that a DB row was logged for each prediction.

Run:  python -m tests.smoke_test
(uses a throwaway SQLite DB in a temp dir; never touches sentiment.db)
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

SAMPLES = [
    ("I absolutely love this product, amazing quality and super fast delivery!", "Positive"),
    ("The product is okay, nothing special but it works fine for the price.", "Neutral"),
    ("Terrible quality, the product broke in two days and support never replied.", "Negative"),
]


def main():
    # 1. Train
    print("== training ==")
    r = subprocess.run(
        [sys.executable, str(BASE_DIR / "src" / "train.py")],
        capture_output=True, text=True, cwd=str(BASE_DIR),
    )
    print(r.stdout[-1200:])
    assert r.returncode == 0, f"train.py failed:\n{r.stderr}"
    assert (BASE_DIR / "models" / "sentiment_model.joblib").exists()
    assert (BASE_DIR / "models" / "metrics.json").exists()

    # 2. Flask test client against a throwaway DB
    tmp = tempfile.mkdtemp()
    os.environ["DATABASE_URL"] = f"sqlite:///{tmp}/test.db"
    import app as app_module

    client = app_module.app.test_client()

    resp = client.get("/health")
    assert resp.status_code == 200, resp.status_code
    assert resp.get_json()["status"] == "ok"
    print("== /health OK ==")

    for text, expected in SAMPLES:
        resp = client.post("/predict", json={"text": text})
        assert resp.status_code == 200, (text, resp.status_code, resp.data)
        out = resp.get_json()
        print(f"[{expected}] -> {out['sentiment']} (conf {out['confidence']}) scores={out['scores']}")
        assert out["sentiment"] == expected, f"expected {expected}, got {out['sentiment']}"
        assert 0.0 < out["confidence"] <= 1.0
        assert set(out["scores"]) == {"positive", "neutral", "negative"}

    stats = client.get("/stats").get_json()
    print("== /stats ==", stats)
    assert stats["total"] == 3, stats
    assert stats["by_sentiment"] == {
        "Positive": 1, "Neutral": 1, "Negative": 1,
    }, stats

    recent = client.get("/recent").get_json()
    assert len(recent["recent"]) == 3

    dash = client.get("/")
    assert dash.status_code == 200 and b"BI Dashboard" in dash.data
    print("\nSMOKE TEST PASSED: train + 3 predictions (one per class) + /health + /stats + /recent + dashboard + DB logging all green.")


if __name__ == "__main__":
    main()
