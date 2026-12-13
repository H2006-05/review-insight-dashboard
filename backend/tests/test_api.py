import os

os.environ["DATABASE_URL"] = "sqlite:///./test_review_nlp.db"

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_keyword_extraction_returns_terms(client):
    response = client.post(
        "/api/v1/keywords/extract",
        json={"texts": ["酒店位置方便，房间干净整洁，服务态度很好"]},
    )
    assert response.status_code == 200
    assert response.json()["keywords"]


def test_keyword_extraction_rejects_blank_text(client):
    response = client.post("/api/v1/keywords/extract", json={"texts": ["   "]})
    assert response.status_code == 422


def test_sentiment_rejects_blank_text(client):
    response = client.post("/api/v1/sentiment/predict", json={"texts": ["  "]})
    assert response.status_code == 422


def test_batch_rejects_blank_title(client):
    response = client.post("/api/v1/analysis/batches", json={"title": "   ", "texts": ["房间干净"]})
    assert response.status_code == 422


def test_sentiment_returns_evaluation_metrics(client):
    response = client.post("/api/v1/sentiment/predict", json={"texts": ["酒店房间很干净，服务也很不错"]})
    assert response.status_code == 200
    payload = response.json()
    assert payload["results"][0]["label"] in {"positive", "negative", "neutral"}
    assert 0 <= payload["results"][0]["score"] <= 1
    assert payload["data_source"] in {"ChnSentiCorp", "内置演示语料"}
    assert set(payload["evaluation"]) == {"accuracy", "precision", "recall", "f1"}


def test_batch_analysis_and_report_flow(client):
    created = client.post(
        "/api/v1/analysis/batches",
        json={"title": "API 测试", "texts": ["房间干净，服务热情，位置方便", "房间太脏了，噪音很大，服务态度差"]},
    )
    assert created.status_code == 200
    batch = created.json()
    assert batch["total_count"] == 2
    assert len(batch["items"]) == 2
    assert all(item["keywords"] for item in batch["items"])

    report = client.post("/api/v1/reports/generate", json={"batch_id": batch["id"]})
    assert report.status_code == 200
    assert "本次共分析 2 条评论" in report.json()["content"]


def test_missing_batch_is_not_found(client):
    response = client.get("/api/v1/batches/999999")
    assert response.status_code == 404


def test_report_rejects_missing_batch(client):
    response = client.post("/api/v1/reports/generate", json={"batch_id": 999999})
    assert response.status_code == 404
