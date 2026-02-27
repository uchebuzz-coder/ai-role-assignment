"""Quality scorer for evaluating article SEO and readability."""
from app.models import Article


class QualityScorer:
    """Evaluates articles against SEO criteria and triggers revision if needed."""

    def score(self, article: Article) -> tuple[float, list]:
        """Score the article and return (score, issues). Score is in [0, 1]."""
        issues = []
        score = 1.0

        if (
            article.seo_data.primary_keyword.lower()
            not in article.content[:500].lower()
        ):
            issues.append("Primary keyword missing from introduction")
            score -= 0.2

        if article.content.count("<h1>") != 1:
            issues.append("H1 should appear exactly once")
            score -= 0.1

        if article.content.count("<h2>") < 3:
            issues.append("At least three H2 headings recommended")
            score -= 0.1

        word_count = len(article.content.split())
        if word_count < 1000:
            issues.append(f"Word count too low: {word_count}")
            score -= 0.2

        return max(score, 0.0), issues
