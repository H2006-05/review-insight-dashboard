import json

from app.nlp.sentiment import train_and_evaluate


if __name__ == "__main__":
    metrics, source, count = train_and_evaluate()
    print(json.dumps({"source": source, "samples": count, **metrics}, ensure_ascii=False, indent=2))
