"""Analyzer service for extracting keywords and topics from SERP data."""
import re
from collections import Counter
from typing import List

from app.models import SERPResult

STOPWORDS = {
    "the", "and", "for", "are", "but", "not", "you", "all", "can", "her",
    "has", "had", "his", "how", "man", "our", "out", "day", "get", "got",
    "new", "now", "old", "see", "way", "who", "did", "its", "let", "put",
    "say", "she", "too", "use", "that", "with", "this", "from", "have",
    "been", "will", "your", "what", "when", "they", "some", "into",
}


class AnalyzerService:
    """Extracts keywords, topics, and FAQ questions from SERP data."""

    def analyze(self, serp_data: List[SERPResult]) -> dict:
        """Analyze SERP results to extract keywords, topics, and FAQ questions."""
        all_text = " ".join([r.title + " " + r.snippet for r in serp_data]).lower()
        words = re.findall(r"\b[a-z]{3,}\b", all_text)
        word_freq = Counter(w for w in words if w not in STOPWORDS)
        top_keywords = [kw for kw, _ in word_freq.most_common(10)]

        topics = []
        for r in serp_data:
            title_lower = r.title.lower()
            if "best" in title_lower:
                topics.append("best practices")
            if "guide" in title_lower:
                topics.append("guide")
            if "how to" in title_lower:
                topics.append("how to")
            if "tools" in title_lower:
                topics.append("tools")

        questions = []
        for r in serp_data:
            if "?" in r.snippet:
                q = r.snippet.split("?")[0] + "?"
                questions.append(q.strip())

        return {
            "primary_keywords": top_keywords[:3] or [serp_data[0].title.split()[0] if serp_data else "topic"],
            "secondary_keywords": top_keywords[3:8],
            "topics": list(set(topics)),
            "faq_questions": questions[:5],
        }
