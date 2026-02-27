"""Content generator for producing SEO-optimized articles."""
from app.models import (
    Article,
    ExternalLink,
    InternalLink,
    Outline,
    SEOData,
)


class ContentGenerator:
    """Produces article text from outline and analysis with SEO metadata."""

    def generate(self, topic: str, outline: Outline, analysis: dict) -> Article:
        """Generate a full article from the outline and analysis."""
        primary_keywords = analysis.get("primary_keywords")
        primary = (
            primary_keywords[0]
            if primary_keywords and isinstance(primary_keywords[0], str)
            else topic
        )
        secondary = analysis.get("secondary_keywords", [])
        secondary_str = ", ".join(secondary) if secondary else "practical solutions"

        intro = (
            f"<p>Are you looking for the best {topic}? In this comprehensive guide, "
            f"we explore the top {primary} solutions that can transform your workflow. "
            f"Whether you need {secondary_str}, we've got you covered.</p>"
        )

        body = ""
        for section in outline.sections:
            body += f"<h2>{section.heading}</h2>"
            if section.heading == "Frequently Asked Questions" and section.key_points:
                for q in section.key_points:
                    body += (
                        f"<p><strong>{q}</strong><br>Answer: This is a placeholder "
                        "answer that addresses the question while using related keywords.</p>"
                    )
            elif section.key_points:
                for point in section.key_points:
                    body += (
                        f"<p>{point}. Here we discuss relevant aspects and include "
                        f"the keyword '{primary}' naturally.</p>"
                    )
            if section.subheadings:
                for sub in section.subheadings:
                    body += (
                        f"<h3>{sub}</h3>"
                        f"<p>Details about {sub} that incorporate secondary keywords.</p>"
                    )

        conclusion = (
            f"<h2>Conclusion</h2><p>Choosing the right {topic} depends on your "
            "specific needs. We hope this guide helped you understand the landscape "
            "and make an informed decision.</p>"
        )

        h1 = outline.h1
        full_content = f"<h1>{h1}</h1>" + intro + body + conclusion

        seo = SEOData(
            title_tag=f"{topic}: The Ultimate Guide for 2025",
            meta_description=(
                f"Discover the best {topic} tools and strategies. Our expert guide "
                f"covers {secondary_str}."
            ),
            primary_keyword=primary,
            secondary_keywords=secondary,
        )

        internal = [
            InternalLink(
                anchor_text="keyword research tools",
                target_topic="SEO keyword research tools",
            ),
            InternalLink(
                anchor_text="content optimization checklist",
                target_topic="content optimization checklist",
            ),
            InternalLink(
                anchor_text="remote team collaboration",
                target_topic="remote team best practices",
            ),
        ]

        external = [
            ExternalLink(
                url="https://www.forbes.com/...",
                title="Forbes: Future of Remote Work",
                placement_context="introduction when discussing trends",
            ),
            ExternalLink(
                url="https://www.gartner.com/...",
                title="Gartner Report on Productivity",
                placement_context="benefits section",
            ),
        ]

        return Article(
            content=full_content,
            outline=outline,
            seo_data=seo,
            internal_links=internal,
            external_links=external,
            faq=outline.faq_questions,
        )
