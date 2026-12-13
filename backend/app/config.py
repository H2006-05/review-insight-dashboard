import os
from pathlib import Path

from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./review_nlp.db")
SENTIMENT_DATA_PATH = Path(
    os.getenv("SENTIMENT_DATA_PATH", str(BACKEND_DIR / "data" / "ChnSentiCorp_htl_all.csv"))
)
SAMPLE_DATA_PATH = BACKEND_DIR / "data" / "sample_reviews.csv"
