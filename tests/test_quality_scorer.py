"""Tests for QualityScorer."""
import pytest
from app.models import Article, ExternalLink, InternalLink, Outline, SEOData, TopicCluster
from app.services.quality import QualityScorer


def _make_article(
    content: str, primary_keyword: str = "productivity", word_count_ok: bool = True
) -> Article:
    """Helper to create an article for testing."""
    outline = Outline(
        h1="Productivity",
        sections=[TopicCluster(heading="Intro", subheadings=[], key_points=[])],
        faq_questions=[],
    )
    if not word_count_ok:
        content = content[:200]
    return Article(
        content=content,
        outline=outline,
        seo_data=SEOData(
            title_tag="Test",
            meta_description="Test",
            primary_keyword=primary_keyword,
            secondary_keywords=[],
        ),
        internal_links=[],
        external_links=[],
        faq=[],
    )


def test_quality_scorer_high_score():
    """Valid article with H1, H2s, keyword, and word count should score well."""
    scorer = QualityScorer()
    content = (
        "<h1>Productivity</h1>"
        "<p>productivity is key for teams.</p>"
        "<h2>Section 1</h2><p>Content here.</p>"
        "<h2>Section 2</h2><p>More content.</p>"
        "<h2>Section 3</h2><p>Even more.</p>"
        + " word" * 1000
    )
    article = _make_article(content)
    score, issues = scorer.score(article)
    assert score >= 0.9
    assert len(issues) == 0


def test_quality_scorer_missing_keyword():
    """Missing primary keyword in intro reduces score."""
    scorer = QualityScorer()
    # Use a primary keyword that does not appear in first 500 chars
    content = (
        "<h1>Unrelated Topic</h1>"
        "<p>This article is about something else entirely.</p>"
        "<h2>A</h2><p>x</p><h2>B</h2><p>y</p><h2>C</h2><p>z</p>"
        + " word" * 1000
    )
    article = _make_article(content, primary_keyword="productivity")
    score, issues = scorer.score(article)
    assert score < 1.0
    assert any("keyword" in i.lower() for i in issues)


def test_quality_scorer_missing_h1():
    """No H1 or multiple H1s reduces score."""
    scorer = QualityScorer()
    content = (
        "<h2>Section 1</h2><p>productivity matters.</p>"
        "<h2>Section 2</h2><p>x</p><h2>Section 3</h2><p>y</p>"
        + " word" * 1000
    )
    article = _make_article(content)
    score, issues = scorer.score(article)
    assert any("h1" in i.lower() for i in issues)
