"""FastAPI application for SEO article generation."""
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.db.manager import JobManager
from app.models import Article, Job, JobStatus
from app.services import Services
from app.services.analyzer import AnalyzerService
from app.services.content import ContentGenerator
from app.services.outline import OutlineGenerator
from app.services.quality import QualityScorer
from app.services.serp import SERPService
from app.worker import Worker


job_manager = JobManager()
services = Services(
    serp=SERPService(),
    analyzer=AnalyzerService(),
    outline_generator=OutlineGenerator(),
    content_generator=ContentGenerator(),
    quality_scorer=QualityScorer(),
)
worker = Worker(job_manager, services)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and start background worker on startup."""
    await worker.start()
    yield


app = FastAPI(title="SEO Article Generator", version="1.0.0", lifespan=lifespan)


class GenerateRequest(BaseModel):
    topic: str
    target_word_count: int = 1500
    language: str = "en"


class GenerateResponse(BaseModel):
    job_id: str
    status: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    article: Optional[Article] = None
    error: Optional[str] = None


@app.post("/generate", response_model=GenerateResponse)
async def generate(request: GenerateRequest):
    """Create a new article generation job."""
    job_id = str(uuid.uuid4())
    job = Job(
        id=job_id,
        topic=request.topic,
        target_word_count=request.target_word_count,
        language=request.language,
        status=JobStatus.PENDING,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    job_manager.create_job(job)
    await worker.enqueue(job_id)
    return GenerateResponse(job_id=job_id, status=job.status.value)


@app.get("/status/{job_id}", response_model=JobStatusResponse)
async def get_status(job_id: str):
    """Get the status and result of a job."""
    job = job_manager.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    article = (
        job.article
        if isinstance(job.article, Article)
        else (Article.model_validate(job.article) if job.article else None)
    )
    return JobStatusResponse(
        job_id=job.id,
        status=job.status.value,
        article=article,
        error=job.error,
    )
