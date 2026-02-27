"""Background worker for processing article generation jobs."""
import asyncio

from app.models import Article, JobStatus, Outline


class Worker:
    """Processes jobs through the article generation pipeline."""

    def __init__(self, job_manager, services):
        self.job_manager = job_manager
        self.services = services
        self._queue: asyncio.Queue[str] = asyncio.Queue()
        self._running = True

    async def start(self) -> None:
        """Start the worker; resume pending jobs and begin processing loop."""
        pending_jobs = self.job_manager.get_pending_jobs()
        for job in pending_jobs:
            await self._queue.put(job.id)
        asyncio.create_task(self._process_loop())

    async def _process_loop(self) -> None:
        """Consume queue and process jobs."""
        while self._running:
            job_id = await self._queue.get()
            asyncio.create_task(self.process_job(job_id))

    async def enqueue(self, job_id: str) -> None:
        """Add a job to the processing queue."""
        await self._queue.put(job_id)

    async def process_job(self, job_id: str) -> None:
        """Process a single job through the pipeline."""
        job = self.job_manager.get_job(job_id)
        if not job:
            return
        try:
            if job.status == JobStatus.PENDING:
                job.status = JobStatus.FETCHING_SERP
                self.job_manager.update_job(job)
                try:
                    serp_data = await self.services.serp.fetch(job.topic)
                except Exception as serp_error:
                    job.status = JobStatus.FAILED
                    job.error = f"SERP fetch failed: {serp_error}"
                    self.job_manager.update_job(job)
                    return
                job.serp_data = serp_data
                job.status = JobStatus.ANALYZING
                self.job_manager.update_job(job)

            if job.status == JobStatus.ANALYZING:
                analysis = self.services.analyzer.analyze(job.serp_data)
                job.analysis = analysis
                job.status = JobStatus.GENERATING_OUTLINE
                self.job_manager.update_job(job)

            if job.status == JobStatus.GENERATING_OUTLINE:
                outline = self.services.outline_generator.generate(
                    job.topic, job.analysis, job.target_word_count
                )
                job.outline = outline.model_dump()
                job.status = JobStatus.GENERATING_CONTENT
                self.job_manager.update_job(job)

            if job.status == JobStatus.GENERATING_CONTENT:
                outline_obj = (
                    job.outline
                    if isinstance(job.outline, Outline)
                    else Outline.model_validate(job.outline)
                )
                article = self.services.content_generator.generate(
                    job.topic, outline_obj, job.analysis
                )
                job.article = article.model_dump()
                job.status = JobStatus.SCORING
                self.job_manager.update_job(job)

            if job.status == JobStatus.SCORING:
                article_obj = (
                    job.article
                    if isinstance(job.article, Article)
                    else Article.model_validate(job.article)
                )
                score, issues = self.services.quality_scorer.score(article_obj)
                if score < 0.7 and job.retries < 2:
                    job.retries += 1
                    job.status = JobStatus.GENERATING_CONTENT
                    self.job_manager.update_job(job)
                    await self.process_job(job_id)
                else:
                    job.status = JobStatus.COMPLETED
                    self.job_manager.update_job(job)
        except Exception as e:
            job.status = JobStatus.FAILED
            job.error = str(e)
            self.job_manager.update_job(job)
