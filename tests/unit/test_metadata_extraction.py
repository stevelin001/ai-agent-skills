"""
Unit tests for video metadata extraction functionality.
"""

import pytest
import json
from unittest.mock import patch, Mock, MagicMock

from video_processor import VideoProcessor


@pytest.mark.unit
class TestVideoMetadataExtraction:
    """Test video metadata extraction methods."""

    @patch('subprocess.run')
    def test_get_video_metadata_success(self, mock_run, video_processor, mock_ffprobe_output):
        """Test successful metadata extraction."""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(mock_ffprobe_output)
        mock_run.return_value = mock_result

        result = video_processor.get_video_metadata()

        assert result["duration_seconds"] == 1258.5
        assert result["duration_formatted"] == "00:20:58"
        assert result["format_name"] == "mov,mp4,m4a,3gp,3g2,mj2"
        assert result["bit_rate"] == 1400000
        assert result["size"] == 35000000

        mock_run.assert_called_once()
        args, kwargs = mock_run.call_args
        assert 'ffprobe' in args[0]
        assert '-print_format' in args[0]
        assert 'json' in args[0]

    @patch('subprocess.run')
    def test_get_video_metadata_ffprobe_failure(self, mock_run, video_processor):
        """Test metadata extraction when ffprobe fails."""
        mock_result = Mock()
        mock_result.returncode = 1
        mock_result.stderr = "ffprobe: command not found"
        mock_run.return_value = mock_result

        result = video_processor.get_video_metadata()

        assert "error" in result
        assert "ffprobe failed" in result["error"]

    @patch('subprocess.run')
    def test_get_video_metadata_subprocess_error(self, mock_run, video_processor):
        """Test metadata extraction with subprocess error."""
        mock_run.side_effect = FileNotFoundError("ffprobe not found")

        result = video_processor.get_video_metadata()

        assert "error" in result
        assert "Failed to extract metadata" in result["error"]
        assert "ffprobe not found" in result["error"]

    @patch('subprocess.run')
    def test_get_video_metadata_invalid_json(self, mock_run, video_processor):
        """Test metadata extraction with invalid JSON output."""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "invalid json output"
        mock_run.return_value = mock_result

        result = video_processor.get_video_metadata()

        assert "error" in result
        assert "Failed to extract metadata" in result["error"]

    @patch('subprocess.run')
    def test_get_video_metadata_no_video_stream(self, mock_run, video_processor):
        """Test metadata extraction when no video stream is found."""
        invalid_output = {
            "streams": [
                {
                    "codec_type": "audio",
                    "duration": "1258.5"
                }
            ],
            "format": {
                "format_name": "mp4",
                "duration": "1258.5",
                "size": "35000000"
            }
        }

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(invalid_output)
        mock_run.return_value = mock_result

        result = video_processor.get_video_metadata()

        assert result["duration_seconds"] is None
        assert result["duration_formatted"] == "00:00:00"

    @patch('subprocess.run')
    def test_get_video_metadata_multiple_video_streams(self, mock_run, video_processor):
        """Test metadata extraction with multiple video streams."""
        multi_stream_output = {
            "streams": [
                {
                    "codec_type": "video",
                    "duration": "1258.5",
                    "width": 1920,
                    "height": 1080
                },
                {
                    "codec_type": "video",
                    "duration": "1200.0",  # Different duration
                    "width": 1280,
                    "height": 720
                }
            ],
            "format": {
                "format_name": "mp4",
                "duration": "1258.5",
                "size": "35000000"
            }
        }

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(multi_stream_output)
        mock_run.return_value = mock_result

        result = video_processor.get_video_metadata()

        # Should use the first video stream found
        assert result["duration_seconds"] == 1258.5

    @patch('subprocess.run')
    def test_get_video_metadata_missing_duration(self, mock_run, video_processor):
        """Test metadata extraction when duration is missing."""
        output_no_duration = {
            "streams": [
                {
                    "codec_type": "video",
                    "width": 1920,
                    "height": 1080
                    # Missing duration field
                }
            ],
            "format": {
                "format_name": "mp4",
                "size": "35000000"
                # Missing duration field
            }
        }

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(output_no_duration)
        mock_run.return_value = mock_result

        result = video_processor.get_video_metadata()

        assert result["duration_seconds"] is None
        assert result["duration_formatted"] == "00:00:00"


@pytest.mark.unit
class TestDurationFormatting:
    """Test duration formatting functionality."""

    def test_format_duration_normal_values(self, video_processor):
        """Test duration formatting with normal values."""
        test_cases = [
            (0, "00:00:00"),
            (1, "00:00:01"),
            (59, "00:00:59"),
            (60, "00:01:00"),
            (61, "00:01:01"),
            (3599, "00:59:59"),
            (3600, "01:00:00"),
            (3661, "01:01:01"),
            (86399, "23:59:59"),
            (86400, "24:00:00"),
            (1258.5, "00:20:58"),  # The actual test case value
        ]

        for seconds, expected in test_cases:
            result = video_processor._format_duration(seconds)
            assert result == expected, f"Failed for {seconds} seconds"

    def test_format_duration_edge_cases(self, video_processor):
        """Test duration formatting with edge cases."""
        test_cases = [
            (None, "00:00:00"),
            (0.0, "00:00:00"),
            (0.5, "00:00:00"),  # Fractions are truncated
            (3661.9, "01:01:01"),  # Fractions are truncated
        ]

        for seconds, expected in test_cases:
            result = video_processor._format_duration(seconds)
            assert result == expected, f"Failed for {seconds} seconds"

    def test_format_duration_large_values(self, video_processor):
        """Test duration formatting with large values."""
        test_cases = [
            (90061, "25:01:01"),  # > 24 hours
            (172800, "48:00:00"),  # Exactly 48 hours
        ]

        for seconds, expected in test_cases:
            result = video_processor._format_duration(seconds)
            assert result == expected, f"Failed for {seconds} seconds"


@pytest.mark.unit
class TestMetadataIntegration:
    """Test integration of metadata with validation."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_validate_video_with_metadata_success(self, mock_stat, mock_exists, mock_run,
                                                sample_video_path, mock_ffprobe_output):
        """Test successful validation that includes metadata."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=35000000)  # 35MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(mock_ffprobe_output)
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)
        result = processor.validate_video()

        assert result["valid"] is True
        assert result["file_size_mb"] == 35.0
        assert result["duration_seconds"] == 1258.5
        assert result["duration_formatted"] == "00:20:58"
        assert result["format_name"] == "mov,mp4,m4a,3gp,3g2,mj2"

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_validate_video_with_metadata_failure(self, mock_stat, mock_exists, mock_run,
                                                sample_video_path):
        """Test validation when metadata extraction fails."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=35000000)

        mock_run.side_effect = FileNotFoundError("ffprobe not found")

        processor = VideoProcessor(sample_video_path)
        result = processor.validate_video()

        # Validation should still succeed, but without metadata
        assert result["valid"] is True
        assert result["file_size_mb"] == 35.0
        assert "duration_seconds" not in result
        assert "duration_formatted" not in result