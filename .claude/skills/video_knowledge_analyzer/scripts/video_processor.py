#!/usr/bin/env python3
"""
Video processing utilities for VideoKnowledgeAnalyzer skill.
This script provides helper functions for video analysis and knowledge extraction.
"""

import os
import json
import subprocess
import re
from typing import List, Dict, Any, Optional
from pathlib import Path

class VideoProcessor:
    """Helper class for video processing operations."""

    def __init__(self, video_path: str):
        self.video_path = Path(video_path)
        self.supported_formats = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv']

    def get_video_metadata(self) -> Dict[str, Any]:
        """Extract video metadata using ffmpeg."""
        try:
            # Get video duration and other metadata
            cmd = [
                'ffprobe', '-v', 'quiet', '-print_format', 'json',
                '-show_format', '-show_streams', str(self.video_path)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode != 0:
                return {"error": f"ffprobe failed: {result.stderr}"}

            probe_data = json.loads(result.stdout)

            # Extract duration from video stream
            duration = None
            for stream in probe_data.get('streams', []):
                if stream.get('codec_type') == 'video':
                    duration = float(stream.get('duration', 0))
                    break

            # Extract format info
            format_info = probe_data.get('format', {})

            return {
                "duration_seconds": duration,
                "duration_formatted": self._format_duration(duration) if duration else "00:00:00",
                "format_name": format_info.get('format_name', 'unknown'),
                "bit_rate": int(format_info.get('bit_rate', 0)) if format_info.get('bit_rate') else None,
                "size": int(format_info.get('size', 0)) if format_info.get('size') else None
            }
        except (subprocess.SubprocessError, json.JSONDecodeError, FileNotFoundError) as e:
            return {"error": f"Failed to extract metadata: {str(e)}"}

    def _format_duration(self, seconds: float) -> str:
        """Format duration in seconds to HH:MM:SS."""
        if not seconds:
            return "00:00:00"
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def validate_video(self) -> Dict[str, Any]:
        """Validate video file and return metadata."""
        if not self.video_path.exists():
            return {"valid": False, "error": "Video file not found"}

        if self.video_path.suffix.lower() not in self.supported_formats:
            return {
                "valid": False,
                "error": f"Unsupported format. Supported formats: {', '.join(self.supported_formats)}"
            }

        file_size = self.video_path.stat().st_size
        file_size_mb = round(file_size / (1024 * 1024), 2)

        # Get video metadata
        metadata = self.get_video_metadata()

        result = {
            "valid": True,
            "file_path": str(self.video_path),
            "file_size": file_size,
            "file_size_mb": file_size_mb,
            "format": self.video_path.suffix.lower()
        }

        # Add metadata if successfully extracted
        if "error" not in metadata:
            result.update(metadata)

        return result

    def calculate_optimal_slices(self, max_slice_size_mb: int = 18) -> List[Dict[str, Any]]:
        """
        Calculate optimal video slicing strategy based on 20MB MCP limit.
        Uses 18MB as target to leave 2MB buffer for safety.
        """
        validation = self.validate_video()
        if not validation["valid"]:
            return []

        file_size_mb = validation["file_size_mb"]
        duration_seconds = validation.get("duration_seconds")

        # If video is within limit, no slicing needed
        if file_size_mb <= max_slice_size_mb:
            return [{
                "slice_number": 1,
                "start_time_seconds": 0,
                "end_time_seconds": duration_seconds if duration_seconds else -1,
                "estimated_size_mb": file_size_mb,
                "description": "Full video (within MCP limit)",
                "ffmpeg_cmd": self._generate_ffmpeg_cmd(0, duration_seconds if duration_seconds else -1)
            }]

        # Calculate optimal slicing based on file size and duration
        if not duration_seconds:
            # Fallback to estimate if duration extraction failed
            return self._fallback_slicing(file_size_mb, max_slice_size_mb)

        # Calculate number of slices needed based on file size
        estimated_slices = max(2, int(file_size_mb / max_slice_size_mb))

        # Calculate slice duration with overlap
        total_duration_with_overlap = duration_seconds + (estimated_slices - 1) * 5  # 5 second overlap
        slice_duration = total_duration_with_overlap / estimated_slices

        slices = []
        for i in range(estimated_slices):
            start_seconds = max(0, i * slice_duration - 5)  # 5 second overlap
            end_seconds = min(duration_seconds, (i + 1) * slice_duration)

            # Calculate estimated slice size based on duration proportion
            duration_ratio = (end_seconds - start_seconds) / duration_seconds
            estimated_size_mb = file_size_mb * duration_ratio

            slices.append({
                "slice_number": i + 1,
                "start_time_seconds": start_seconds,
                "end_time_seconds": end_seconds,
                "start_time_formatted": self._format_duration(start_seconds),
                "end_time_formatted": self._format_duration(end_seconds),
                "estimated_size_mb": round(estimated_size_mb, 2),
                "description": f"Slice {i + 1}: {self._format_duration(start_seconds)} - {self._format_duration(end_seconds)} (~{estimated_size_mb:.1f}MB)",
                "ffmpeg_cmd": self._generate_ffmpeg_cmd(start_seconds, end_seconds)
            })

        return slices

    def _fallback_slicing(self, file_size_mb: float, max_slice_size_mb: int) -> List[Dict[str, Any]]:
        """Fallback slicing when duration extraction fails."""
        estimated_slices = max(2, int(file_size_mb / max_slice_size_mb))
        estimated_duration_per_slice = 600  # Assume 10 minutes per slice as fallback

        slices = []
        for i in range(estimated_slices):
            start_seconds = i * estimated_duration_per_slice - 5 if i > 0 else 0
            end_seconds = (i + 1) * estimated_duration_per_slice
            estimated_size_mb = file_size_mb / estimated_slices

            slices.append({
                "slice_number": i + 1,
                "start_time_seconds": start_seconds,
                "end_time_seconds": end_seconds,
                "start_time_formatted": self._format_duration(start_seconds),
                "end_time_formatted": self._format_duration(end_seconds),
                "estimated_size_mb": round(estimated_size_mb, 2),
                "description": f"Slice {i + 1}: {self._format_duration(start_seconds)} - {self._format_duration(end_seconds)} (~{estimated_size_mb:.1f}MB, estimated)",
                "ffmpeg_cmd": self._generate_ffmpeg_cmd(start_seconds, end_seconds)
            })

        return slices

    def _generate_ffmpeg_cmd(self, start_seconds: float, end_seconds: float) -> str:
        """Generate ffmpeg command for creating a slice."""
        input_file = str(self.video_path)
        slice_number = self._get_slice_counter()
        output_file = f"{self.video_path.stem}_slice_{slice_number}.mp4"

        if end_seconds == -1:
            # Full video
            return f'ffmpeg -i "{input_file}" -c copy "{output_file}"'
        else:
            # Create slice
            duration = end_seconds - start_seconds
            return f'ffmpeg -ss {start_seconds:.2f} -i "{input_file}" -t {duration:.2f} -c copy "{output_file}"'

    def _get_slice_counter(self) -> int:
        """Get current slice counter for unique naming."""
        if not hasattr(self, '_slice_counter'):
            self._slice_counter = 1
        else:
            self._slice_counter += 1
        return self._slice_counter

    def extract_subtitles_info(self) -> Dict[str, Any]:
        """Get subtitle information from video."""
        # This would integrate with actual subtitle extraction libraries
        # For now, return placeholder information
        return {
            "has_subtitles": False,
            "subtitle_languages": [],
            "subtitle_extraction_needed": True
        }

    def generate_processing_plan(self) -> Dict[str, Any]:
        """Generate a complete video processing plan."""
        validation = self.validate_video()
        if not validation["valid"]:
            return {"error": validation["error"]}

        slices = self.calculate_optimal_slices()
        subtitle_info = self.extract_subtitles_info()

        return {
            "video_info": validation,
            "processing_strategy": {
                "total_slices": len(slices),
                "slices": slices,
                "subtitle_processing": subtitle_info,
                "keyframe_extraction": {
                    "focus_areas": ["content_changes", "slide_transitions", "scene_changes"],
                    "extraction_method": "automatic_detection"
                }
            },
            "output_format": {
                "mindmap_type": "html_interactive",
                "include_timestamps": True,
                "include_keyframes": True,
                "include_subtitles": True
            }
        }

def main():
    """Example usage of the VideoProcessor."""
    import sys

    if len(sys.argv) != 2:
        print("Usage: python video_processor.py <video_path>")
        sys.exit(1)

    video_path = sys.argv[1]
    processor = VideoProcessor(video_path)

    # Validate video
    validation = processor.validate_video()
    print("Video Validation:", json.dumps(validation, indent=2))

    if validation["valid"]:
        # Generate processing plan
        plan = processor.generate_processing_plan()
        print("\nProcessing Plan:", json.dumps(plan, indent=2))

if __name__ == "__main__":
    main()