"""Outline generator for building article structure from analysis."""
from app.models import Outline, TopicCluster


class OutlineGenerator:
    """Builds a hierarchical outline from extracted topics and analysis."""

    def generate(self, topic: str, analysis: dict, target_word_count: int) -> Outline:
        """Generate an outline based on the topic and analysis."""
        h1 = topic.title()
        main_topics = analysis.get("topics", [])
        if not main_topics:
            main_topics = [
                "Introduction",
                "Key Benefits",
                "Top Tools",
                "How to Choose",
                "Conclusion",
            ]
        sections = []
        for t in main_topics:
            cluster = TopicCluster(
                heading=t.title() if isinstance(t, str) else str(t).title(),
                subheadings=[
                    f"Subpoint 1 for {t}",
                    f"Subpoint 2 for {t}",
                ],
                key_points=[f"Key point about {t}"],
            )
            sections.append(cluster)

        faq = analysis.get("faq_questions", [])
        if faq:
            sections.append(
                TopicCluster(
                    heading="Frequently Asked Questions",
                    key_points=faq,
                )
            )
        return Outline(h1=h1, sections=sections, faq_questions=faq)
