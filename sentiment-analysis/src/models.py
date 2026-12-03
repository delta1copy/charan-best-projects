"""SQLAlchemy model for prediction logging.

One row per /predict call: the input text, predicted sentiment,
confidence score and timestamp. Works with SQLite (default, for
demo/testing) and MySQL (set DATABASE_URL, e.g.
mysql+pymysql://user:pass@localhost:3306/sentiment_db).
"""
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class PredictionLog(Base):
    __tablename__ = "prediction_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(Text, nullable=False)
    sentiment = Column(String(20), nullable=False)  # Positive / Neutral / Negative
    confidence = Column(Float, nullable=False)       # 0.0 - 1.0
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    def as_dict(self):
        return {
            "id": self.id,
            "text": self.text,
            "sentiment": self.sentiment,
            "confidence": round(float(self.confidence), 4),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


def get_engine(database_url: str):
    connect_args = {}
    if database_url.startswith("sqlite"):
        # SQLite needs this flag for Flask's threaded server
        connect_args = {"check_same_thread": False}
    return create_engine(database_url, connect_args=connect_args)


def init_db(database_url: str):
    engine = get_engine(database_url)
    Base.metadata.create_all(engine)
    return engine


def get_session(database_url: str):
    engine = get_engine(database_url)
    return sessionmaker(bind=engine)()
