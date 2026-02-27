"""Job manager for CRUD operations and persistence."""
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.models import Base, JobDB, JobStatusDB
from app.models import (
    Article,
    Job,
    JobStatus,
    Outline,
    SERPResult,
)


def _status_to_db(status: JobStatus) -> JobStatusDB:
    """Convert Pydantic JobStatus to DB enum."""
    return JobStatusDB(status.value)


def _status_from_db(status: JobStatusDB) -> JobStatus:
    """Convert DB enum to Pydantic JobStatus."""
    return JobStatus(status.value)


class JobManager:
    """Manages job persistence and retrieval."""

    def __init__(self, db_path: str = "data/articles.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(
            f"sqlite:///{db_path}",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine, autoflush=False, autocommit=False)

    def create_job(self, job: Job) -> None:
        """Persist a new job."""
        db_job = JobDB(
            id=job.id,
            topic=job.topic,
            target_word_count=job.target_word_count,
            language=job.language,
            status=_status_to_db(job.status),
            created_at=job.created_at,
            updated_at=job.updated_at,
            retries=job.retries,
            serp_data=_serialize_serp(job.serp_data),
            analysis=job.analysis,
            outline=_serialize_outline(job.outline),
            article=_serialize_article(job.article),
            error=job.error,
        )
        with self.Session() as session:
            session.add(db_job)
            session.commit()

    def get_job(self, job_id: str) -> Optional[Job]:
        """Retrieve a job by ID."""
        with self.Session() as session:
            db_job = session.query(JobDB).filter(JobDB.id == job_id).first()
            if not db_job:
                return None
            return _row_to_job(db_job)

    def get_pending_jobs(self) -> List[Job]:
        """Get jobs that are not completed or failed (for resume)."""
        excluded = {JobStatusDB.completed, JobStatusDB.failed}
        with self.Session() as session:
            rows = (
                session.query(JobDB)
                .filter(~JobDB.status.in_(excluded))
                .all()
            )
            return [_row_to_job(row) for row in rows]

    def update_job(self, job: Job) -> None:
        """Update an existing job."""
        with self.Session() as session:
            db_job = session.query(JobDB).filter(JobDB.id == job.id).first()
            if not db_job:
                return
            db_job.topic = job.topic
            db_job.target_word_count = job.target_word_count
            db_job.language = job.language
            db_job.status = _status_to_db(job.status)
            db_job.updated_at = datetime.now(timezone.utc)
            db_job.retries = job.retries
            db_job.serp_data = _serialize_serp(job.serp_data)
            db_job.analysis = job.analysis
            db_job.outline = _serialize_outline(job.outline)
            db_job.article = _serialize_article(job.article)
            db_job.error = job.error
            session.commit()


def _serialize_serp(serp_data: Optional[list]) -> Optional[list]:
    if serp_data is None:
        return None
    return [s.model_dump() if hasattr(s, "model_dump") else s for s in serp_data]


def _serialize_outline(outline: Optional[object]) -> Optional[dict]:
    if outline is None:
        return None
    if hasattr(outline, "model_dump"):
        return outline.model_dump()
    return outline if isinstance(outline, dict) else None


def _serialize_article(article: Optional[object]) -> Optional[dict]:
    if article is None:
        return None
    if hasattr(article, "model_dump"):
        return article.model_dump()
    return article if isinstance(article, dict) else None


def _row_to_job(row: JobDB) -> Job:
    """Convert a JobDB row to a Job model."""
    serp_data = None
    if row.serp_data:
        serp_data = [SERPResult.model_validate(s) for s in row.serp_data]

    outline = None
    if row.outline:
        outline = Outline.model_validate(row.outline)

    article = None
    if row.article:
        article = Article.model_validate(row.article)

    return Job(
        id=row.id,
        topic=row.topic,
        target_word_count=row.target_word_count,
        language=row.language,
        status=_status_from_db(row.status),
        created_at=row.created_at,
        updated_at=row.updated_at,
        retries=row.retries or 0,
        serp_data=serp_data,
        analysis=row.analysis,
        outline=outline,
        article=article,
        error=row.error,
    )
