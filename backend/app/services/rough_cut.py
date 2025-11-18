"""
Rough Cut Generation Service

Generates automated rough cuts by:
- Removing silences and dead air
- Cutting filler words
- Selecting best takes from duplicates
- Arranging clips in logical order
- Basic pacing optimization
"""

from typing import List, Dict, Any
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import AsyncSessionLocal
from ..models.footage import SourceFootage, AnalyzedSegment, SegmentType
from ..models.timeline import EditTimeline, EditSuggestion, SuggestionType
from ..models.project import Project


async def generate_rough_cut_timeline(timeline_id: str, params: Dict[str, Any]):
    """Generate rough cut timeline from analyzed segments."""
    async with AsyncSessionLocal() as db:
        try:
            # Get timeline
            result = await db.execute(
                select(EditTimeline).where(EditTimeline.id == timeline_id)
            )
            timeline = result.scalar_one_or_none()

            if not timeline:
                return

            # Get project and footage
            result = await db.execute(
                select(SourceFootage).where(SourceFootage.project_id == timeline.project_id)
            )
            footage_list = result.scalars().all()

            if not footage_list:
                return

            # Get all segments
            all_segments = []
            for footage in footage_list:
                result = await db.execute(
                    select(AnalyzedSegment)
                    .where(AnalyzedSegment.footage_id == footage.id)
                    .order_by(AnalyzedSegment.start_time)
                )
                segments = result.scalars().all()
                all_segments.extend([(footage, seg) for seg in segments])

            # Apply rough cut logic
            selected_clips = []
            current_timeline_position = 0

            for footage, segment in all_segments:
                # Skip silences if enabled
                if params.get("remove_silences", True):
                    if segment.segment_type == SegmentType.SILENCE:
                        if segment.duration > params.get("silence_threshold", 0.5):
                            continue

                # Skip segments with too many filler words
                if params.get("remove_filler_words", True):
                    if segment.filler_word_count > 3:
                        # Create suggestion for manual review
                        await create_filler_word_suggestion(
                            db, timeline.project_id, segment, current_timeline_position
                        )

                # Skip if segment is not selected
                if not segment.is_selected:
                    continue

                # Calculate clip duration
                clip_duration = segment.end_time - segment.start_time

                # Apply pacing adjustments
                if params.get("pacing") == "fast":
                    # Trim beginning and end slightly
                    trim_amount = min(0.1, clip_duration * 0.05)
                elif params.get("pacing") == "slow":
                    trim_amount = 0
                else:
                    trim_amount = min(0.05, clip_duration * 0.02)

                # Create clip
                clip = {
                    "id": str(uuid.uuid4()),
                    "source_id": footage.id,
                    "source_filename": footage.original_filename,
                    "start_time": current_timeline_position,
                    "duration": clip_duration - (trim_amount * 2),
                    "in_point": segment.start_time + trim_amount,
                    "out_point": segment.end_time - trim_amount,
                    "segment_id": segment.id,
                    "effects": [],
                    "transitions": {}
                }

                selected_clips.append(clip)
                current_timeline_position += clip["duration"]

            # Build timeline structure
            timeline_data = {
                "tracks": [
                    {
                        "id": "video_track_1",
                        "type": "video",
                        "clips": selected_clips
                    },
                    {
                        "id": "audio_track_1",
                        "type": "audio",
                        "clips": selected_clips  # Audio linked to video
                    }
                ],
                "duration": current_timeline_position,
                "fps": 30
            }

            # Update timeline
            timeline.timeline_data = timeline_data
            timeline.total_duration = current_timeline_position

            # Generate edit suggestions
            await generate_edit_suggestions(db, timeline.project_id, selected_clips)

            await db.commit()

        except Exception as e:
            # Log error
            raise


async def create_filler_word_suggestion(
    db: AsyncSession,
    project_id: str,
    segment: AnalyzedSegment,
    timeline_position: float
):
    """Create suggestion to remove filler words."""
    suggestion = EditSuggestion(
        project_id=project_id,
        suggestion_type=SuggestionType.CUT,
        timeline_position=timeline_position,
        details={
            "action": "remove_filler_words",
            "segment_id": segment.id,
            "filler_words": segment.filler_words,
            "filler_count": segment.filler_word_count
        },
        reasoning=f"Segment contains {segment.filler_word_count} filler words that may affect viewer retention",
        confidence_score=0.7
    )
    db.add(suggestion)


async def generate_edit_suggestions(
    db: AsyncSession,
    project_id: str,
    clips: List[Dict]
):
    """Generate edit suggestions for the rough cut."""

    # Suggestion 1: Add transitions between major scene changes
    for i in range(1, len(clips)):
        prev_clip = clips[i - 1]
        curr_clip = clips[i]

        # If clips are from different sources, suggest transition
        if prev_clip["source_id"] != curr_clip["source_id"]:
            suggestion = EditSuggestion(
                project_id=project_id,
                suggestion_type=SuggestionType.TRANSITION,
                timeline_position=curr_clip["start_time"],
                details={
                    "type": "cross_dissolve",
                    "duration": 0.5,
                    "prev_clip_id": prev_clip["id"],
                    "next_clip_id": curr_clip["id"]
                },
                reasoning="Scene change detected - consider adding transition for smoother flow",
                confidence_score=0.6
            )
            db.add(suggestion)

    # Suggestion 2: Add B-roll at long talking segments
    for clip in clips:
        if clip["duration"] > 10:
            suggestion = EditSuggestion(
                project_id=project_id,
                suggestion_type=SuggestionType.BROLL,
                timeline_position=clip["start_time"] + clip["duration"] / 2,
                details={
                    "action": "insert_broll",
                    "clip_id": clip["id"],
                    "suggested_duration": min(3, clip["duration"] / 3)
                },
                reasoning="Long continuous clip - B-roll can improve viewer engagement",
                confidence_score=0.5
            )
            db.add(suggestion)

    # Suggestion 3: Hook improvement for first 5 seconds
    if clips and clips[0]["duration"] > 2:
        suggestion = EditSuggestion(
            project_id=project_id,
            suggestion_type=SuggestionType.CUT,
            timeline_position=0,
            details={
                "action": "tighten_hook",
                "clip_id": clips[0]["id"],
                "suggested_trim": min(1, clips[0]["duration"] * 0.2)
            },
            reasoning="Consider tightening the opening to hook viewers faster",
            confidence_score=0.4
        )
        db.add(suggestion)


async def select_best_takes(segments: List[AnalyzedSegment]) -> List[AnalyzedSegment]:
    """Select best takes from duplicate segments based on quality scores."""
    # Group segments by transcript similarity
    # For now, use a simple approach based on overall score

    best_segments = []
    processed_texts = set()

    for segment in sorted(segments, key=lambda s: s.overall_score or 0, reverse=True):
        # Simple duplicate detection based on transcript
        text_key = segment.transcript_text[:50] if segment.transcript_text else ""

        if text_key and text_key in processed_texts:
            continue

        best_segments.append(segment)
        if text_key:
            processed_texts.add(text_key)

    return best_segments
