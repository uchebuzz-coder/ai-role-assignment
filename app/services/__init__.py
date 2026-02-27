"""Services for SEO article generation."""
from dataclasses import dataclass

from app.services.analyzer import AnalyzerService
from app.services.content import ContentGenerator
from app.services.outline import OutlineGenerator
from app.services.quality import QualityScorer
from app.services.serp import SERPService


@dataclass
class Services:
    """Container for all article generation services."""

    serp: SERPService
    analyzer: AnalyzerService
    outline_generator: OutlineGenerator
    content_generator: ContentGenerator
    quality_scorer: QualityScorer
