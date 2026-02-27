"""Tests for ContentGenerator."""
import pytest
from app.models import Outline, TopicCluster
from app.services.content import ContentGenerator


def test_content_has_h1_and_h2s():
    """Verify article has exactly one H1 and multiple H2s."""
    generator = ContentGenerator()
    outline = Outline(
        h1="Test Topic",
        sections=[
            TopicCluster(heading="Section 1", subheadings=[], key_points=["Point 1"]),
            TopicCluster(heading="Section 2", subheadings=[], key_points=["Point 2"]),
            TopicCluster(heading="Section 3", subheadings=[], key_points=["Point 3"]),
        ],
        faq_questions=[],
    )
    analysis = {
        "primary_keywords": ["test"],
        "secondary_keywords": ["keyword"],
    }
    article = generator.generate("Test Topic", outline, analysis)
    assert article.content.count("<h1>") == 1
    assert article.content.count("<h2>") >= 3
    assert "Test Topic" in article.content
    assert article.seo_data.primary_keyword == "test"
    assert len(article.internal_links) >= 3
    assert len(article.external_links) >= 2
