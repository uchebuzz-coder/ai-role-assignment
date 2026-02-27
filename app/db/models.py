"""SQLAlchemy models for job persistence."""
import enum
from sqlalchemy import Column, String, DateTime, Integer, Enum as SQLEnum
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class JobStatusDB(enum.Enum):
    pending = "pending"
    fetching_serp = "fetching_serp"
    analyzing = "analyzing"
    generating_outline = "generating_outline"
    generating_content = "generating_content"
    scoring = "scoring"
    completed = "completed"
    failed = "failed"


class JobDB(Base):
    __tablename__ = "jobs"

    id = Column(String, primary_key=True)
    topic = Column(String)
    target_word_count = Column(Integer, default=1500)
    language = Column(String, default="en")
    status = Column(SQLEnum(JobStatusDB))
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    retries = Column(Integer, default=0)
    serp_data = Column(JSON)
    analysis = Column(JSON)
    outline = Column(JSON)
    article = Column(JSON)
    error = Column(String)
