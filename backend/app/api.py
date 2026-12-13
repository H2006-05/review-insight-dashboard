from collections import Counter

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.db import get_db
from app.models import AnalysisBatch, AnalysisReport, AnalysisResult, Comment
from app.nlp.keywords import extract_keywords
from app.nlp.sentiment import predict_sentiment
from app.schemas import (
    AnalysisItem,
    BatchCreateRequest,
    BatchListItem,
    BatchResponse,
    DashboardResponse,
    KeywordResponse,
    ReportGenerateRequest,
    ReportResponse,
    SentimentResponse,
    TextRequest,
)


router = APIRouter(prefix="/api/v1")


def _batch_payload(batch: AnalysisBatch, db: Session) -> BatchResponse:
    comments = db.scalars(
        select(Comment)
        .options(joinedload(Comment.result))
        .where(Comment.batch_id == batch.id)
        .order_by(Comment.id)
    ).unique().all()
    items = [
        AnalysisItem(
            comment_id=comment.id,
            text=comment.content,
            label=comment.result.sentiment_label,
            score=comment.result.sentiment_score,
            keywords=comment.result.keywords_json,
        )
        for comment in comments
        if comment.result
    ]
    return BatchResponse(
        id=batch.id,
        title=batch.title,
        total_count=batch.total_count,
        positive_count=batch.positive_count,
        negative_count=batch.negative_count,
        neutral_count=batch.neutral_count,
        created_at=batch.created_at,
        items=items,
    )


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/keywords/extract", response_model=KeywordResponse)
def keywords(request: TextRequest):
    return {"keywords": extract_keywords(request.texts)}


@router.post("/sentiment/predict", response_model=SentimentResponse)
def sentiment(request: TextRequest):
    results, metrics, source = predict_sentiment(request.texts)
    return {"results": results, "evaluation": metrics, "data_source": source}


@router.post("/analysis/batches", response_model=BatchResponse)
def create_batch(request: BatchCreateRequest, db: Session = Depends(get_db)):
    predictions, _, _ = predict_sentiment(request.texts)
    batch = AnalysisBatch(title=request.title.strip(), total_count=len(request.texts))
    batch.positive_count = sum(item["label"] == "positive" for item in predictions)
    batch.negative_count = sum(item["label"] == "negative" for item in predictions)
    batch.neutral_count = sum(item["label"] == "neutral" for item in predictions)
    db.add(batch)
    db.flush()

    for text, prediction in zip(request.texts, predictions):
        comment = Comment(batch_id=batch.id, content=text)
        db.add(comment)
        db.flush()
        db.add(
            AnalysisResult(
                comment_id=comment.id,
                sentiment_label=prediction["label"],
                sentiment_score=prediction["score"],
                keywords_json=extract_keywords([text], top_k=5),
            )
        )
    db.commit()
    db.refresh(batch)
    return _batch_payload(batch, db)


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(db: Session = Depends(get_db)):
    batches = db.scalars(select(AnalysisBatch).order_by(AnalysisBatch.created_at.desc()).limit(6)).all()
    totals = db.execute(
        select(
            func.count(AnalysisResult.id),
            func.sum(AnalysisResult.sentiment_label == "positive"),
            func.sum(AnalysisResult.sentiment_label == "negative"),
            func.sum(AnalysisResult.sentiment_label == "neutral"),
        )
    ).one()
    total_comments = int(totals[0] or 0)
    return DashboardResponse(
        total_batches=int(db.scalar(select(func.count(AnalysisBatch.id))) or 0),
        total_comments=total_comments,
        positive_count=int(totals[1] or 0),
        negative_count=int(totals[2] or 0),
        neutral_count=int(totals[3] or 0),
        recent_batches=[BatchListItem.model_validate(batch) for batch in batches],
    )


@router.get("/batches", response_model=list[BatchListItem])
def list_batches(db: Session = Depends(get_db), limit: int = Query(default=50, ge=1, le=100)):
    batches = db.scalars(select(AnalysisBatch).order_by(AnalysisBatch.created_at.desc()).limit(limit)).all()
    return [BatchListItem.model_validate(batch) for batch in batches]


@router.get("/batches/{batch_id}", response_model=BatchResponse)
def get_batch(batch_id: int, db: Session = Depends(get_db)):
    batch = db.get(AnalysisBatch, batch_id)
    if batch is None:
        raise HTTPException(status_code=404, detail="分析任务不存在")
    return _batch_payload(batch, db)


@router.post("/reports/generate", response_model=ReportResponse)
def generate_report(request: ReportGenerateRequest, db: Session = Depends(get_db)):
    batch = db.get(AnalysisBatch, request.batch_id)
    if batch is None:
        raise HTTPException(status_code=404, detail="分析任务不存在")
    rows = db.scalars(
        select(AnalysisResult)
        .join(Comment)
        .where(Comment.batch_id == batch.id)
    ).all()
    keyword_counts = Counter(
        item["word"]
        for result in rows
        for item in (result.keywords_json or [])
    )
    top_keywords = [word for word, _ in keyword_counts.most_common(8)]
    total = max(batch.total_count, 1)
    stats = {
        "total": batch.total_count,
        "positive": batch.positive_count,
        "negative": batch.negative_count,
        "neutral": batch.neutral_count,
        "positive_ratio": round(batch.positive_count / total, 4),
        "negative_ratio": round(batch.negative_count / total, 4),
        "neutral_ratio": round(batch.neutral_count / total, 4),
        "keywords": top_keywords,
    }
    report_content = (
        "评论分析报告：" + batch.title + "\n"
        + "本次共分析 " + str(batch.total_count) + " 条评论，其中正向 " + str(batch.positive_count)
        + " 条，负向 " + str(batch.negative_count) + " 条，中性 " + str(batch.neutral_count) + " 条。\n"
        + "正向占比 " + str(round(stats["positive_ratio"] * 100, 1)) + "%；负向占比 "
        + str(round(stats["negative_ratio"] * 100, 1)) + "%。\n"
        + "高频关键词：" + ("、".join(top_keywords) if top_keywords else "暂无") + "。\n"
        + "结论：本报告由情感分类统计和关键词提取结果按模板生成，建议结合原始评论复核低置信度及中性结果。"
    )
    report = AnalysisReport(batch_id=batch.id, content=report_content, stats_json=stats)
    db.add(report)
    db.commit()
    db.refresh(report)
    return ReportResponse(
        id=report.id,
        batch_id=report.batch_id,
        content=report.content,
        stats=report.stats_json,
        created_at=report.created_at,
    )
