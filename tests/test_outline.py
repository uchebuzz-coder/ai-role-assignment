"""Tests for OutlineGenerator."""
import pytest
from app.services.outline import OutlineGenerator


def test_outline_has_structure():
    """Verify outline has h1, sections, and faq_questions."""
    generator = OutlineGenerator()
    analysis = {
        "primary_keywords": ["productivity"],
        "secondary_keywords": ["tools", "remote"],
        "topics": ["guide", "best practices"],
        "faq_questions": ["What is the best tool?"],
    }
    outline = generator.generate("best productivity tools", analysis, 1500)
    assert outline.h1 == "Best Productivity Tools"
    assert len(outline.sections) >= 2
    assert outline.faq_questions == ["What is the best tool?"]


def test_outline_fallback_topics():
    """Verify fallback topics when analysis has none."""
    generator = OutlineGenerator()
    outline = generator.generate("test topic", {"topics": []}, 1500)
    assert len(outline.sections) >= 4
    assert any(
        "Introduction" in s.heading or "Key Benefits" in s.heading
        for s in outline.sections
    )
