"""
Asset Suggestion Service

Generates B-roll and asset suggestions based on:
- Transcript content analysis
- Visual context
- Common patterns
"""

from typing import List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.footage import SourceFootage, AnalyzedSegment
from ..models.assets import AssetSuggestion
from .asset_search import search_stock_assets


# Keywords that suggest B-roll opportunities
BROLL_TRIGGERS = {
    "technology": ["computer", "laptop", "phone", "coding", "software"],
    "nature": ["trees", "forest", "ocean", "sky", "mountains"],
    "business": ["office", "meeting", "teamwork", "handshake", "presentation"],
    "food": ["cooking", "restaurant", "kitchen", "eating", "ingredients"],
    "travel": ["airplane", "airport", "city", "hotel", "sightcase"],
    "fitness": ["gym", "workout", "running", "exercise", "sports"],
    "education": ["classroom", "books", "studying", "writing", "school"],
    "money": ["cash", "coins", "wallet", "banking", "investment"],
}


async def generate_broll_suggestions(
    project_id: str,
    db: AsyncSession
) -> List[AssetSuggestion]:
    """Generate B-roll suggestions based on transcript analysis."""

    # Get all footage for project
    result = await db.execute(
        select(SourceFootage).where(SourceFootage.project_id == project_id)
    )
    footage_list = result.scalars().all()

    suggestions = []

    for footage in footage_list:
        # Get speech segments
        result = await db.execute(
            select(AnalyzedSegment)
            .where(
                AnalyzedSegment.footage_id == footage.id,
                AnalyzedSegment.segment_type == "speech"
            )
            .order_by(AnalyzedSegment.start_time)
        )
        segments = result.scalars().all()

        for segment in segments:
            if not segment.transcript_text:
                continue

            # Find trigger words
            text_lower = segment.transcript_text.lower()

            for category, keywords in BROLL_TRIGGERS.items():
                for keyword in keywords:
                    if keyword in text_lower:
                        # Search for related B-roll
                        assets, _ = await search_stock_assets(
                            query=keyword,
                            asset_type="broll",
                            page=1,
                            page_size=3
                        )

                        if assets:
                            # Create suggestion
                            suggestion = AssetSuggestion(
                                project_id=project_id,
                                timeline_position=segment.start_time,
                                duration=min(3.0, segment.duration),
                                asset_type="broll",
                                stock_asset_id=None,
                                search_terms=[keyword, category],
                                context_text=segment.transcript_text[:100],
                                relevance_score=0.7
                            )
                            db.add(suggestion)
                            suggestions.append(suggestion)
                            break  # One suggestion per segment

                if suggestions and suggestions[-1].timeline_position == segment.start_time:
                    break  # Already added suggestion for this segment

    await db.commit()

    return suggestions


def extract_keywords_from_text(text: str) -> List[str]:
    """Extract relevant keywords from text for B-roll search."""
    # Simple keyword extraction
    # In production, use NLP/NER for better results

    stop_words = {
        "the", "a", "an", "is", "are", "was", "were", "be", "been",
        "being", "have", "has", "had", "do", "does", "did", "will",
        "would", "could", "should", "may", "might", "must", "shall",
        "i", "you", "he", "she", "it", "we", "they", "this", "that",
        "and", "or", "but", "in", "on", "at", "to", "for", "with",
        "about", "into", "through", "during", "before", "after",
        "of", "from", "up", "down", "out", "off", "over", "under",
        "so", "just", "very", "really", "actually", "basically"
    }

    words = text.lower().split()
    keywords = []

    for word in words:
        # Clean word
        word = ''.join(c for c in word if c.isalnum())

        if len(word) > 3 and word not in stop_words:
            keywords.append(word)

    return list(set(keywords))[:5]  # Return top 5 unique keywords
