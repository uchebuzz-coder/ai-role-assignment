"""Tests for SERPService."""
import pytest
from app.services.serp import SERPService


@pytest.mark.asyncio
async def test_serp_returns_10_results():
    """Verify SERPService returns 10 mock results."""
    service = SERPService()
    results = await service.fetch("best productivity tools")
    assert len(results) == 10
    for i, r in enumerate(results):
        assert r.rank == i + 1
        assert r.url
        assert r.title
        assert r.snippet
        assert "best productivity tools" in r.title.lower() or "productivity" in r.title.lower()


@pytest.mark.asyncio
async def test_serp_varies_by_topic():
    """Verify SERP results vary based on topic."""
    service = SERPService()
    results_a = await service.fetch("productivity tools")
    results_b = await service.fetch("project management")
    assert results_a[0].title != results_b[0].title
    assert "productivity" in results_a[0].title
    assert "project management" in results_b[0].title
