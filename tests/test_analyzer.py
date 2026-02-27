"""Tests for AnalyzerService."""
import pytest
from app.models import SERPResult
from app.services.analyzer import AnalyzerService


def test_analyzer_service():
    """Verify AnalyzerService extracts primary keywords from SERP data."""
    serp = [
        SERPResult(
            rank=1,
            url="https://example.com/productivity",
            title="Best Productivity Tools",
            snippet="Top tools for remote teams that boost productivity.",
        ),
    ]
    analyzer = AnalyzerService()
    analysis = analyzer.analyze(serp)
    assert "productivity" in analysis["primary_keywords"]
    assert "primary_keywords" in analysis
    assert "secondary_keywords" in analysis
    assert "topics" in analysis
    assert "faq_questions" in analysis
