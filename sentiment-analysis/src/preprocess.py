"""Text preprocessing for the Customer Sentiment Analysis System.

Pipeline: regex cleaning -> lowercase -> tokenize -> stopword removal
-> lemmatization.

Lemmatization path: tries NLTK WordNetLemmatizer (downloads 'wordnet'
and 'omw-1.4' on first use). If the download is unavailable (offline /
proxy), falls back to a small built-in irregular-forms map + suffix
rules. The module records which path is active in LEMMATIZER_MODE so
the report/README can state it honestly.
"""
import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

STOPWORDS = set(ENGLISH_STOP_WORDS)

# --- Lemmatizer: NLTK WordNet if available, else rule-based fallback ---
LEMMATIZER_MODE = "rule-based fallback"
_wnl = None

try:
    import warnings

    import nltk
    from nltk.stem import WordNetLemmatizer

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            nltk.data.find("corpora/wordnet")
        except LookupError:
            nltk.download("wordnet", quiet=True)
        try:
            nltk.data.find("corpora/omw-1.4")
        except LookupError:
            nltk.download("omw-1.4", quiet=True)
    _wnl = WordNetLemmatizer()
    # sanity check that the lemmatizer actually works
    if _wnl.lemmatize("running", pos="v") == "run":
        LEMMATIZER_MODE = "NLTK WordNetLemmatizer"
    else:
        _wnl = None
except Exception:
    _wnl = None

_IRREGULAR = {
    "bought": "buy", "brought": "bring", "broke": "break", "broken": "break",
    "came": "come", "went": "go", "gone": "go", "took": "take",
    "taken": "take", "gave": "give", "given": "give", "made": "make",
    "stopped": "stop", "working": "work", "works": "work", "worked": "work",
    "feels": "feel", "felt": "feel", "loved": "love", "loves": "love",
    "hated": "hate", "arrived": "arrive", "delivered": "deliver",
    "damaged": "damage", "charges": "charge", "charged": "charge",
    "services": "service", "products": "product", "reviews": "review",
    "prices": "price", "issues": "issue", "orders": "order",
    "running": "run", "using": "use", "using": "use", "used": "use",
    "trying": "try", "tried": "try", "getting": "get", "got": "get",
    "better": "good", "best": "good", "worse": "bad", "worst": "bad",
    "children": "child", "men": "man", "women": "woman",
}


def _rule_lemmatize(token: str) -> str:
    if token in _IRREGULAR:
        return _IRREGULAR[token]
    if len(token) > 4 and token.endswith("ing"):
        stem = token[:-3]
        if stem and len(stem) > 1 and stem[-1] == stem[-2] and stem[-1] not in "aeiou":
            stem = stem[:-1]
        return stem
    if len(token) > 3 and token.endswith("ed"):
        stem = token[:-2]
        if stem.endswith("i"):
            stem = stem[:-1] + "y"
        return stem
    if len(token) > 3 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 4 and token.endswith("sses"):
        return token[:-2]
    if len(token) > 4 and token.endswith(("ches", "shes", "xes", "zes")):
        return token[:-2]
    if len(token) > 3 and token.endswith("s") and not token.endswith(("ss", "us", "is")):
        return token[:-1]
    return token


def lemmatize(token: str) -> str:
    if _wnl is not None:
        try:
            lemma = _wnl.lemmatize(token, pos="v")
            if lemma != token:
                return lemma
            return _wnl.lemmatize(token)
        except Exception:
            pass
    return _rule_lemmatize(token)


_URL_RE = re.compile(r"https?://\S+|www\.\S+")
_MENTION_RE = re.compile(r"@\w+")
_HASHTAG_RE = re.compile(r"#(\w+)")
_NON_LETTER_RE = re.compile(r"[^a-z\s]")
_MULTI_SPACE_RE = re.compile(r"\s+")


def clean_text(text: str) -> str:
    """Clean one review and return a space-joined string of lemmas."""
    if not isinstance(text, str):
        text = "" if text is None else str(text)
    text = text.lower()
    text = _URL_RE.sub(" ", text)          # strip URLs
    text = _MENTION_RE.sub(" ", text)      # strip @mentions
    text = _HASHTAG_RE.sub(r"\1", text)    # keep hashtag word, drop '#'
    text = _NON_LETTER_RE.sub(" ", text)   # keep letters only
    text = _MULTI_SPACE_RE.sub(" ", text).strip()
    tokens = [
        lemmatize(tok)
        for tok in text.split()
        if tok not in STOPWORDS and len(tok) > 1
    ]
    return " ".join(tokens)


if __name__ == "__main__":
    print("Lemmatizer mode:", LEMMATIZER_MODE)
    samples = [
        "I LOVED the wireless headphones!!! Check https://example.com — best purchase ever @seller #happy",
        "The food delivery was running late, the biryani arrived damaged and I am very disappointed.",
        "It is okay, the product works fine but nothing special, average quality overall.",
    ]
    for s in samples:
        print("-", clean_text(s))
