"""Pydantic models for the SEO article generation system."""
from enum import Enum
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    PENDING = "pending"
    FETCHING_SERP = "fetching_serp"
    ANALYZING = "analyzing"
    GENERATING_OUTLINE = "generating_outline"
    GENERATING_CONTENT = "generating_content"
    SCORING = "scoring"
    COMPLETED = "completed"
    FAILED = "failed"


class SERPResult(BaseModel):
    rank: int
    url: str
    title: str
    snippet: str


class KeywordInfo(BaseModel):
    keyword: str
    frequency: int = 1
    is_primary: bool = False


class TopicCluster(BaseModel):
    heading: str
    subheadings: List[str] = []
    key_points: List[str] = []


class Outline(BaseModel):
    h1: str
    sections: List[TopicCluster]
    faq_questions: List[str] = []


class InternalLink(BaseModel):
    anchor_text: str
    target_topic: str
    suggested_url: Optional[str] = None


class ExternalLink(BaseModel):
    url: str
    title: str
    placement_context: str


class SEOData(BaseModel):
    title_tag: str
    meta_description: str
    primary_keyword: str
    secondary_keywords: List[str] = []


class Article(BaseModel):
    content: str
    outline: Outline
    seo_data: SEOData
    internal_links: List[InternalLink]
    external_links: List[ExternalLink]
    faq: List[str] = []


class Job(BaseModel):
    id: str
    topic: str
    target_word_count: int = 1500
    language: str = "en"
    status: JobStatus
    created_at: datetime
    updated_at: datetime
    retries: int = 0
    serp_data: Optional[List[SERPResult]] = None
    analysis: Optional[dict] = None
    outline: Optional[Outline] = None
    article: Optional[Article] = None
    error: Optional[str] = None
