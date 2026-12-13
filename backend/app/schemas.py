from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TextRequest(BaseModel):
    texts: list[str] = Field(min_length=1, max_length=100)

    @field_validator("texts")
    @classmethod
    def validate_texts(cls, texts: list[str]) -> list[str]:
        cleaned = [text.strip() for text in texts]
        if any(not text for text in cleaned):
            raise ValueError("文本不能为空")
        if any(len(text) > 2000 for text in cleaned):
            raise ValueError("单条文本不能超过 2000 字符")
        return cleaned


class BatchCreateRequest(TextRequest):
    title: str = Field(min_length=1, max_length=120)

    @field_validator("title")
    @classmethod
    def validate_title(cls, title: str) -> str:
        if not title.strip():
            raise ValueError("任务名称不能为空")
        return title.strip()


class ReportGenerateRequest(BaseModel):
    batch_id: int = Field(gt=0)


class KeywordItem(BaseModel):
    word: str
    weight: float


class KeywordResponse(BaseModel):
    keywords: list[KeywordItem]


class SentimentItem(BaseModel):
    text: str
    label: Literal["positive", "negative", "neutral"]
    score: float


class SentimentResponse(BaseModel):
    results: list[SentimentItem]
    evaluation: dict[str, float]
    data_source: str


class AnalysisItem(BaseModel):
    comment_id: int
    text: str
    label: Literal["positive", "negative", "neutral"]
    score: float
    keywords: list[KeywordItem]


class BatchResponse(BaseModel):
    id: int
    title: str
    total_count: int
    positive_count: int
    negative_count: int
    neutral_count: int
    created_at: datetime
    items: list[AnalysisItem]


class ReportResponse(BaseModel):
    id: int
    batch_id: int
    content: str
    stats: dict
    created_at: datetime


class BatchListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    total_count: int
    positive_count: int
    negative_count: int
    neutral_count: int
    created_at: datetime


class DashboardResponse(BaseModel):
    total_batches: int
    total_comments: int
    positive_count: int
    negative_count: int
    neutral_count: int
    recent_batches: list[BatchListItem]
