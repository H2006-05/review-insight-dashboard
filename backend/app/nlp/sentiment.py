from csv import DictReader
from functools import lru_cache
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from app.config import SAMPLE_DATA_PATH, SENTIMENT_DATA_PATH


NEUTRAL_THRESHOLD = 0.55


def _read_csv(path: Path) -> tuple[list[str], list[int]]:
    texts, labels = [], []
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = DictReader(file)
        if not reader.fieldnames or "label" not in reader.fieldnames:
            raise ValueError("语料 CSV 必须包含 label 字段")
        text_column = "review" if "review" in reader.fieldnames else "text"
        if text_column not in reader.fieldnames:
            raise ValueError("语料 CSV 必须包含 review 或 text 字段")
        for row in reader:
            text = (row.get(text_column) or "").strip()
            raw_label = (row.get("label") or "").strip().lower()
            if not text or raw_label not in {"0", "1", "negative", "positive"}:
                continue
            texts.append(text)
            labels.append(1 if raw_label in {"1", "positive"} else 0)
    return texts, labels


def _load_training_data() -> tuple[list[str], list[int], str]:
    if SENTIMENT_DATA_PATH.exists():
        texts, labels = _read_csv(SENTIMENT_DATA_PATH)
        if len(set(labels)) == 2 and len(texts) >= 20:
            return texts, labels, "ChnSentiCorp"
    texts, labels = _read_csv(SAMPLE_DATA_PATH)
    return texts, labels, "内置演示语料"


def _pipeline() -> Pipeline:
    return Pipeline(
        [
            ("tfidf", TfidfVectorizer(analyzer="char", ngram_range=(1, 2), min_df=1, max_features=50000, sublinear_tf=True)),
            ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)),
        ]
    )


@lru_cache(maxsize=1)
def get_sentiment_model() -> tuple[Pipeline, dict[str, float], str]:
    texts, labels, source = _load_training_data()
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    model = _pipeline()
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    metrics = {
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "precision": round(float(precision_score(y_test, predictions, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, predictions, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, predictions, zero_division=0)), 4),
    }
    model.fit(texts, labels)
    return model, metrics, source


def predict_sentiment(texts: list[str]) -> tuple[list[dict], dict[str, float], str]:
    model, metrics, source = get_sentiment_model()
    probabilities = model.predict_proba(texts)
    results = []
    for text, row in zip(texts, probabilities):
        index = int(row.argmax())
        confidence = float(row[index])
        label = "neutral" if confidence < NEUTRAL_THRESHOLD else ("positive" if int(model.classes_[index]) == 1 else "negative")
        results.append({"text": text, "label": label, "score": round(confidence, 4)})
    return results, metrics, source


def train_and_evaluate() -> tuple[dict[str, float], str, int]:
    texts, labels, source = _load_training_data()
    _, metrics, _ = get_sentiment_model()
    return metrics, source, len(texts)
