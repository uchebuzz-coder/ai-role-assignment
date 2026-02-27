"""Integration tests for the full article generation flow."""
import os
import tempfile
import time

import pytest
from fastapi.testclient import TestClient

from app import main as app_module
from app.db.manager import JobManager
from app.main import app
from app.services import Services
from app.services.analyzer import AnalyzerService
from app.services.content import ContentGenerator
from app.services.outline import OutlineGenerator
from app.services.quality import QualityScorer
from app.services.serp import SERPService
from app.worker import Worker


@pytest.fixture
def temp_db():
    """Use a temporary database for tests."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    try:
        os.unlink(path)
    except OSError:
        pass


@pytest.fixture
def client(temp_db):
    """Create test client with temporary database."""
    job_manager = JobManager(db_path=temp_db)
    services = Services(
        serp=SERPService(),
        analyzer=AnalyzerService(),
        outline_generator=OutlineGenerator(),
        content_generator=ContentGenerator(),
        quality_scorer=QualityScorer(),
    )
    worker = Worker(job_manager, services)
    app_module.job_manager = job_manager
    app_module.worker = worker
    with TestClient(app) as c:
        yield c


def test_generate_and_poll(client):
    """Create job via API, poll until completed, assert article structure."""
    resp = client.post(
        "/generate",
        json={"topic": "best productivity tools", "target_word_count": 1500},
    )
    assert resp.status_code == 200
    data = resp.json()
    job_id = data["job_id"]
    assert data["status"] == "pending"

    for _ in range(50):
        status_resp = client.get(f"/status/{job_id}")
        assert status_resp.status_code == 200
        status_data = status_resp.json()
        status = status_data["status"]
        if status == "completed":
            article = status_data.get("article")
            assert article is not None
            assert "content" in article
            assert article["content"].count("<h1>") == 1
            assert article["content"].count("<h2>") >= 3
            assert "seo_data" in article
            assert "primary_keyword" in article["seo_data"]
            assert len(article.get("internal_links", [])) >= 3
            assert len(article.get("external_links", [])) >= 2
            return
        if status == "failed":
            pytest.fail(f"Job failed: {status_data.get('error')}")
        time.sleep(0.1)
    pytest.fail("Job did not complete within timeout")
