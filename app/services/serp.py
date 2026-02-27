"""SERP service for fetching search results."""
from typing import List

from app.models import SERPResult


class SERPService:
    """Fetches top search results. Uses mock data for demonstration."""

    async def fetch(self, topic: str) -> List[SERPResult]:
        """Fetch top 10 search results for the given topic."""
        mock_titles = [
            f"10 Best {topic} Tools 2025",
            f"How to Choose {topic}",
            f"The Complete Guide to {topic}",
            f"{topic}: Everything You Need to Know",
            f"Top 15 {topic} for Remote Teams",
            f"{topic} Best Practices in 2025",
            f"A Beginner's Guide to {topic}",
            f"{topic} Comparison: Which One to Pick?",
            f"Why {topic} Matters for Your Business",
            f"{topic} Tips and Tricks",
        ]
        mock_snippets = [
            "Discover the top tools and strategies that help teams collaborate effectively.",
            "A complete guide to choosing the right solution for your needs.",
            "Learn everything about the latest trends and best practices.",
            "Comprehensive overview covering all aspects of the topic.",
            "Compare top solutions and find the best fit for your workflow.",
            "Expert tips for getting the most out of your setup.",
            "Step-by-step instructions for beginners.",
            "Side-by-side comparison to help you decide.",
            "Explore the benefits and key considerations.",
            "Practical advice from industry experts.",
        ]
        return [
            SERPResult(
                rank=i + 1,
                url=f"https://example.com/{topic.replace(' ', '-').lower()}-{i + 1}",
                title=title,
                snippet=snippet,
            )
            for i, (title, snippet) in enumerate(zip(mock_titles, mock_snippets))
        ]
