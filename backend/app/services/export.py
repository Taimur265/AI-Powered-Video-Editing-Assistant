"""
Export Service

Handles exporting projects to various formats:
- MP4/MOV video files
- Premiere Pro XML
- DaVinci Resolve XML
- Final Cut Pro FCPXML
"""

import os
import subprocess
from datetime import datetime
from typing import Dict, Any
import xml.etree.ElementTree as ET
from xml.dom import minidom

from sqlalchemy import select

from ..core.database import AsyncSessionLocal
from ..core.config import settings
from ..models.export import ExportJob, ExportStatus, ExportFormat
from ..models.timeline import EditTimeline
from ..models.footage import SourceFootage


async def process_export(export_id: str):
    """Process an export job."""
    async with AsyncSessionLocal() as db:
        try:
            # Get export job
            result = await db.execute(
                select(ExportJob).where(ExportJob.id == export_id)
            )
            export_job = result.scalar_one_or_none()

            if not export_job:
                return

            # Update status
            export_job.status = ExportStatus.PROCESSING
            export_job.started_at = datetime.utcnow()
            await db.commit()

            # Get timeline
            result = await db.execute(
                select(EditTimeline).where(EditTimeline.id == export_job.timeline_id)
            )
            timeline = result.scalar_one_or_none()

            if not timeline:
                raise Exception("Timeline not found")

            # Create export directory
            export_dir = os.path.join(settings.EXPORT_DIR, export_job.project_id)
            os.makedirs(export_dir, exist_ok=True)

            # Process based on format
            if export_job.export_format in [ExportFormat.MP4, ExportFormat.MOV]:
                output_path = await export_video(
                    db, timeline, export_job.settings, export_dir, export_id
                )
            elif export_job.export_format == ExportFormat.PREMIERE_XML:
                output_path = await export_premiere_xml(
                    db, timeline, export_dir, export_id
                )
            elif export_job.export_format == ExportFormat.DAVINCI_XML:
                output_path = await export_davinci_xml(
                    db, timeline, export_dir, export_id
                )
            elif export_job.export_format == ExportFormat.FCPXML:
                output_path = await export_fcpxml(
                    db, timeline, export_dir, export_id
                )
            else:
                raise Exception(f"Unsupported export format: {export_job.export_format}")

            # Update job
            export_job.status = ExportStatus.COMPLETED
            export_job.output_path = output_path
            export_job.completed_at = datetime.utcnow()

            # Get file size
            if os.path.exists(output_path):
                export_job.output_size = str(os.path.getsize(output_path))

            await db.commit()

        except Exception as e:
            export_job.status = ExportStatus.FAILED
            export_job.error_message = str(e)
            await db.commit()
            raise


async def export_video(
    db,
    timeline: EditTimeline,
    settings_dict: Dict[str, Any],
    export_dir: str,
    export_id: str
) -> str:
    """Export timeline as video file."""

    # Get all source files
    project_id = timeline.project_id
    result = await db.execute(
        select(SourceFootage).where(SourceFootage.project_id == project_id)
    )
    footage_map = {f.id: f for f in result.scalars().all()}

    # Build FFmpeg filter complex
    clips = timeline.timeline_data.get("tracks", [{}])[0].get("clips", [])

    if not clips:
        raise Exception("No clips in timeline")

    # Generate concat file
    concat_file = os.path.join(export_dir, f"{export_id}_concat.txt")
    with open(concat_file, 'w') as f:
        for clip in clips:
            source = footage_map.get(clip["source_id"])
            if source:
                f.write(f"file '{source.file_path}'\n")
                f.write(f"inpoint {clip['in_point']}\n")
                f.write(f"outpoint {clip['out_point']}\n")

    # Export settings
    resolution = settings_dict.get("resolution", "1920x1080")
    fps = settings_dict.get("fps", 30)
    bitrate = settings_dict.get("bitrate", "10M")

    output_ext = settings_dict.get("format", "mp4")
    output_path = os.path.join(export_dir, f"{export_id}.{output_ext}")

    # FFmpeg command
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", concat_file,
        "-vf", f"scale={resolution.replace('x', ':')}",
        "-r", str(fps),
        "-b:v", bitrate,
        "-c:v", "libx264",
        "-c:a", "aac",
        "-b:a", settings_dict.get("audio_bitrate", "192k"),
        output_path
    ]

    subprocess.run(cmd, check=True, capture_output=True)

    # Cleanup
    os.remove(concat_file)

    return output_path


async def export_premiere_xml(db, timeline: EditTimeline, export_dir: str, export_id: str) -> str:
    """Export timeline as Premiere Pro XML."""

    # Get footage
    result = await db.execute(
        select(SourceFootage).where(SourceFootage.project_id == timeline.project_id)
    )
    footage_map = {f.id: f for f in result.scalars().all()}

    # Build XML
    root = ET.Element("xmeml", version="5")
    project = ET.SubElement(root, "project")
    ET.SubElement(project, "name").text = f"Export_{export_id}"

    # Sequence
    sequence = ET.SubElement(project, "children")
    seq = ET.SubElement(sequence, "sequence")
    ET.SubElement(seq, "name").text = timeline.name or "Timeline"

    # Media
    media = ET.SubElement(seq, "media")
    video = ET.SubElement(media, "video")
    track = ET.SubElement(video, "track")

    # Add clips
    clips = timeline.timeline_data.get("tracks", [{}])[0].get("clips", [])
    fps = timeline.timeline_data.get("fps", 30)

    for clip in clips:
        source = footage_map.get(clip["source_id"])
        if not source:
            continue

        clipitem = ET.SubElement(track, "clipitem")
        ET.SubElement(clipitem, "name").text = source.original_filename
        ET.SubElement(clipitem, "start").text = str(int(clip["start_time"] * fps))
        ET.SubElement(clipitem, "end").text = str(int((clip["start_time"] + clip["duration"]) * fps))
        ET.SubElement(clipitem, "in").text = str(int(clip["in_point"] * fps))
        ET.SubElement(clipitem, "out").text = str(int(clip["out_point"] * fps))

        # File reference
        file_elem = ET.SubElement(clipitem, "file")
        ET.SubElement(file_elem, "pathurl").text = f"file://{source.file_path}"

    # Pretty print
    xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")

    output_path = os.path.join(export_dir, f"{export_id}.xml")
    with open(output_path, 'w') as f:
        f.write(xml_str)

    return output_path


async def export_davinci_xml(db, timeline: EditTimeline, export_dir: str, export_id: str) -> str:
    """Export timeline as DaVinci Resolve XML."""
    # Similar to Premiere XML with DaVinci-specific attributes
    return await export_premiere_xml(db, timeline, export_dir, export_id)


async def export_fcpxml(db, timeline: EditTimeline, export_dir: str, export_id: str) -> str:
    """Export timeline as Final Cut Pro XML."""

    # Get footage
    result = await db.execute(
        select(SourceFootage).where(SourceFootage.project_id == timeline.project_id)
    )
    footage_map = {f.id: f for f in result.scalars().all()}

    # Build FCPXML
    root = ET.Element("fcpxml", version="1.9")
    library = ET.SubElement(root, "library")
    event = ET.SubElement(library, "event", name=f"Export_{export_id}")
    project = ET.SubElement(event, "project", name=timeline.name or "Timeline")

    # Sequence
    sequence = ET.SubElement(project, "sequence")

    # Spine
    spine = ET.SubElement(sequence, "spine")

    # Add clips
    clips = timeline.timeline_data.get("tracks", [{}])[0].get("clips", [])

    for clip in clips:
        source = footage_map.get(clip["source_id"])
        if not source:
            continue

        # Calculate duration in FCPXML format (rational time)
        duration_frames = int(clip["duration"] * 30)  # Assuming 30fps
        start_frames = int(clip["in_point"] * 30)

        asset_clip = ET.SubElement(spine, "asset-clip",
            name=source.original_filename,
            duration=f"{duration_frames}/30s",
            start=f"{start_frames}/30s",
            format="r1"
        )

    # Pretty print
    xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")

    output_path = os.path.join(export_dir, f"{export_id}.fcpxml")
    with open(output_path, 'w') as f:
        f.write(xml_str)

    return output_path
