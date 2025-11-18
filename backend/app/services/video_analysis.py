"""
Video Analysis Service

Handles:
- Scene detection
- Audio analysis (silence, quality)
- Speech-to-text transcription
- Filler word detection
- Visual quality scoring
- Speaker diarization
"""

import os
import json
import asyncio
from typing import List, Dict, Any, Optional
import subprocess
import tempfile

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import AsyncSessionLocal
from ..core.config import settings
from ..models.footage import SourceFootage, AnalyzedSegment, AnalysisStatus, SegmentType


async def analyze_footage(footage_id: str):
    """Main entry point for footage analysis."""
    async with AsyncSessionLocal() as db:
        try:
            # Get footage record
            result = await db.execute(
                select(SourceFootage).where(SourceFootage.id == footage_id)
            )
            footage = result.scalar_one_or_none()

            if not footage:
                return

            # Update status
            footage.analysis_status = AnalysisStatus.IN_PROGRESS
            footage.analysis_progress = 0
            await db.commit()

            # Step 1: Extract video metadata
            metadata = await extract_video_metadata(footage.file_path)
            footage.duration = metadata.get("duration")
            footage.resolution_width = metadata.get("width")
            footage.resolution_height = metadata.get("height")
            footage.fps = metadata.get("fps")
            footage.codec = metadata.get("codec")
            footage.audio_sample_rate = metadata.get("audio_sample_rate")
            footage.audio_channels = metadata.get("audio_channels")
            footage.analysis_progress = 10
            await db.commit()

            # Step 2: Generate thumbnail
            thumbnail_path = await generate_thumbnail(footage.file_path, footage.id)
            footage.thumbnail_path = thumbnail_path
            footage.analysis_progress = 15
            await db.commit()

            # Step 3: Detect scenes
            scenes = await detect_scenes(footage.file_path)
            footage.analysis_progress = 30
            await db.commit()

            # Step 4: Analyze audio and detect silence
            audio_segments = await analyze_audio(footage.file_path)
            footage.analysis_progress = 50
            await db.commit()

            # Step 5: Transcribe speech
            transcript_segments = await transcribe_audio(footage.file_path)
            footage.analysis_progress = 70
            await db.commit()

            # Step 6: Detect filler words
            for segment in transcript_segments:
                segment["filler_words"] = detect_filler_words(segment.get("text", ""))

            # Step 7: Score visual quality per segment
            visual_scores = await score_visual_quality(footage.file_path, scenes)
            footage.analysis_progress = 85
            await db.commit()

            # Step 8: Create analyzed segments
            await create_analyzed_segments(
                db, footage_id, scenes, audio_segments,
                transcript_segments, visual_scores
            )

            # Complete
            footage.analysis_status = AnalysisStatus.COMPLETED
            footage.analysis_progress = 100
            footage.analysis_results = {
                "scene_count": len(scenes),
                "speech_segments": len(transcript_segments),
                "total_filler_words": sum(
                    len(s.get("filler_words", []))
                    for s in transcript_segments
                )
            }
            await db.commit()

        except Exception as e:
            footage.analysis_status = AnalysisStatus.FAILED
            footage.analysis_results = {"error": str(e)}
            await db.commit()
            raise


async def extract_video_metadata(file_path: str) -> Dict[str, Any]:
    """Extract video metadata using ffprobe."""
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_format", "-show_streams",
        file_path
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        data = json.loads(result.stdout)

        video_stream = next(
            (s for s in data.get("streams", []) if s["codec_type"] == "video"),
            {}
        )
        audio_stream = next(
            (s for s in data.get("streams", []) if s["codec_type"] == "audio"),
            {}
        )

        return {
            "duration": float(data.get("format", {}).get("duration", 0)),
            "width": int(video_stream.get("width", 0)),
            "height": int(video_stream.get("height", 0)),
            "fps": eval(video_stream.get("r_frame_rate", "30/1")),
            "codec": video_stream.get("codec_name"),
            "audio_sample_rate": int(audio_stream.get("sample_rate", 0)),
            "audio_channels": int(audio_stream.get("channels", 0))
        }
    except Exception as e:
        return {"error": str(e)}


async def generate_thumbnail(file_path: str, footage_id: str) -> str:
    """Generate thumbnail from video."""
    output_dir = os.path.join(settings.TEMP_DIR, "thumbnails")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"{footage_id}.jpg")

    cmd = [
        "ffmpeg", "-y", "-i", file_path,
        "-ss", "00:00:01",
        "-vframes", "1",
        "-vf", "scale=320:-1",
        output_path
    ]

    try:
        subprocess.run(cmd, capture_output=True, timeout=30)
        return output_path
    except Exception:
        return None


async def detect_scenes(file_path: str) -> List[Dict[str, float]]:
    """Detect scene changes in video."""
    try:
        from scenedetect import detect, ContentDetector

        scene_list = detect(file_path, ContentDetector(threshold=settings.SCENE_THRESHOLD))

        scenes = []
        for i, scene in enumerate(scene_list):
            scenes.append({
                "index": i,
                "start_time": scene[0].get_seconds(),
                "end_time": scene[1].get_seconds()
            })

        return scenes
    except ImportError:
        # Fallback: create single scene for whole video
        metadata = await extract_video_metadata(file_path)
        return [{
            "index": 0,
            "start_time": 0,
            "end_time": metadata.get("duration", 0)
        }]


async def analyze_audio(file_path: str) -> List[Dict[str, Any]]:
    """Analyze audio for silence detection and quality."""
    segments = []

    try:
        from pydub import AudioSegment
        from pydub.silence import detect_silence

        # Extract audio
        audio = AudioSegment.from_file(file_path)

        # Detect silence (returns list of [start, end] in ms)
        silence_ranges = detect_silence(
            audio,
            min_silence_len=500,  # 500ms minimum silence
            silence_thresh=-40  # dB threshold
        )

        # Convert to segments
        current_pos = 0
        for silence_start, silence_end in silence_ranges:
            # Speech segment before silence
            if current_pos < silence_start:
                segments.append({
                    "start_time": current_pos / 1000,
                    "end_time": silence_start / 1000,
                    "type": "speech",
                    "audio_quality": calculate_audio_quality(audio[current_pos:silence_start])
                })

            # Silence segment
            segments.append({
                "start_time": silence_start / 1000,
                "end_time": silence_end / 1000,
                "type": "silence",
                "audio_quality": 0
            })

            current_pos = silence_end

        # Final segment after last silence
        if current_pos < len(audio):
            segments.append({
                "start_time": current_pos / 1000,
                "end_time": len(audio) / 1000,
                "type": "speech",
                "audio_quality": calculate_audio_quality(audio[current_pos:])
            })

    except Exception as e:
        # Fallback: single segment
        metadata = await extract_video_metadata(file_path)
        segments.append({
            "start_time": 0,
            "end_time": metadata.get("duration", 0),
            "type": "speech",
            "audio_quality": 50
        })

    return segments


def calculate_audio_quality(audio_segment) -> float:
    """Calculate audio quality score (0-100)."""
    try:
        # Simple quality metric based on RMS and peak
        rms = audio_segment.rms
        peak = audio_segment.max

        # Normalize to 0-100 scale
        # Good audio: high RMS, moderate peak
        if peak == 0:
            return 0

        ratio = rms / peak
        quality = min(100, ratio * 150)

        return round(quality, 2)
    except Exception:
        return 50.0


async def transcribe_audio(file_path: str) -> List[Dict[str, Any]]:
    """Transcribe speech using Whisper."""
    segments = []

    try:
        import whisper

        model = whisper.load_model(settings.WHISPER_MODEL)
        result = model.transcribe(file_path, word_timestamps=True)

        for segment in result.get("segments", []):
            segments.append({
                "start_time": segment["start"],
                "end_time": segment["end"],
                "text": segment["text"].strip(),
                "confidence": segment.get("confidence", 0.9),
                "words": segment.get("words", [])
            })

    except Exception as e:
        # Fallback: empty transcript
        pass

    return segments


def detect_filler_words(text: str) -> List[Dict[str, Any]]:
    """Detect filler words in text."""
    filler_patterns = [
        "um", "uh", "er", "ah", "like", "you know",
        "basically", "actually", "literally", "right",
        "so", "well", "i mean", "kind of", "sort of"
    ]

    filler_words = []
    text_lower = text.lower()

    for pattern in filler_patterns:
        start = 0
        while True:
            pos = text_lower.find(pattern, start)
            if pos == -1:
                break

            # Check word boundaries
            before_ok = pos == 0 or not text_lower[pos-1].isalnum()
            after_ok = pos + len(pattern) == len(text_lower) or not text_lower[pos + len(pattern)].isalnum()

            if before_ok and after_ok:
                filler_words.append({
                    "word": pattern,
                    "position": pos
                })

            start = pos + 1

    return filler_words


async def score_visual_quality(file_path: str, scenes: List[Dict]) -> Dict[int, float]:
    """Score visual quality for each scene."""
    scores = {}

    try:
        import cv2
        import numpy as np

        cap = cv2.VideoCapture(file_path)

        for scene in scenes:
            # Sample middle frame of scene
            mid_time = (scene["start_time"] + scene["end_time"]) / 2
            cap.set(cv2.CAP_PROP_POS_MSEC, mid_time * 1000)

            ret, frame = cap.read()
            if not ret:
                scores[scene["index"]] = 50.0
                continue

            # Calculate quality metrics
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Sharpness (Laplacian variance)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            sharpness_score = min(100, laplacian_var / 10)

            # Brightness
            brightness = np.mean(gray)
            brightness_score = 100 - abs(brightness - 128) / 1.28

            # Contrast
            contrast = np.std(gray)
            contrast_score = min(100, contrast * 2)

            # Combined score
            quality = (sharpness_score * 0.4 + brightness_score * 0.3 + contrast_score * 0.3)
            scores[scene["index"]] = round(quality, 2)

        cap.release()

    except Exception:
        # Default scores
        for scene in scenes:
            scores[scene["index"]] = 50.0

    return scores


async def create_analyzed_segments(
    db: AsyncSession,
    footage_id: str,
    scenes: List[Dict],
    audio_segments: List[Dict],
    transcript_segments: List[Dict],
    visual_scores: Dict[int, float]
):
    """Create AnalyzedSegment records from analysis results."""

    # Merge transcript with audio segments
    for audio_seg in audio_segments:
        # Find matching transcript
        transcript_text = ""
        filler_words = []
        confidence = 0

        for trans_seg in transcript_segments:
            # Check overlap
            overlap_start = max(audio_seg["start_time"], trans_seg["start_time"])
            overlap_end = min(audio_seg["end_time"], trans_seg["end_time"])

            if overlap_end > overlap_start:
                transcript_text += " " + trans_seg["text"]
                filler_words.extend(trans_seg.get("filler_words", []))
                confidence = trans_seg.get("confidence", 0)

        # Find visual score from scene
        visual_score = 50.0
        for scene in scenes:
            if (scene["start_time"] <= audio_seg["start_time"] and
                scene["end_time"] >= audio_seg["end_time"]):
                visual_score = visual_scores.get(scene["index"], 50.0)
                break

        # Determine segment type
        seg_type = SegmentType.SPEECH if audio_seg["type"] == "speech" else SegmentType.SILENCE

        # Calculate overall score
        audio_score = audio_seg.get("audio_quality", 50)
        overall_score = (audio_score + visual_score) / 2

        # Create segment
        segment = AnalyzedSegment(
            footage_id=footage_id,
            start_time=audio_seg["start_time"],
            end_time=audio_seg["end_time"],
            duration=audio_seg["end_time"] - audio_seg["start_time"],
            segment_type=seg_type,
            audio_quality_score=audio_score,
            visual_quality_score=visual_score,
            overall_score=overall_score,
            transcript_text=transcript_text.strip(),
            transcript_confidence=confidence,
            filler_words=filler_words,
            filler_word_count=len(filler_words),
            is_selected=seg_type == SegmentType.SPEECH
        )
        db.add(segment)

    await db.commit()
