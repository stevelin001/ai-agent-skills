"""
Unit tests for video validation functionality.
"""

import pytest
import os
from pathlib import Path
from unittest.mock import patch, Mock

from video_processor import VideoProcessor


@pytest.mark.unit
class TestVideoValidation:
    """Test video validation methods."""

    def test_init_with_valid_path(self):
        """Test VideoProcessor initialization with valid path."""
        video_path = "/path/to/video.mp4"
        processor = VideoProcessor(video_path)

        assert processor.video_path == Path(video_path)
        assert ".mp4" in processor.supported_formats
        assert ".avi" in processor.supported_formats
        assert len(processor.supported_formats) == 6

    def test_supported_formats(self):
        """Test all supported video formats."""
        expected_formats = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv']
        processor = VideoProcessor("dummy.mp4")

        assert processor.supported_formats == expected_formats

    @patch('os.path.exists')
    def test_validate_video_file_not_found(self, mock_exists, video_processor):
        """Test validation when video file doesn't exist."""
        mock_exists.return_value = False

        result = video_processor.validate_video()

        assert result["valid"] is False
        assert "Video file not found" in result["error"]

    @patch('os.path.exists')
    @patch('os.stat')
    def test_validate_video_unsupported_format(self, mock_stat, mock_exists, temp_video_dir):
        """Test validation with unsupported file format."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=1000000)

        unsupported_path = os.path.join(temp_video_dir, "test.xyz")
        processor = VideoProcessor(unsupported_path)

        result = processor.validate_video()

        assert result["valid"] is False
        assert "Unsupported format" in result["error"]
        assert ".mp4" in result["error"]

    @patch('os.path.exists')
    @patch('os.stat')
    def test_validate_video_supported_format_success(self, mock_stat, mock_exists, sample_video_path):
        """Test successful validation with supported format."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=35000000)  # 35MB

        processor = VideoProcessor(sample_video_path)

        result = processor.validate_video()

        assert result["valid"] is True
        assert result["file_path"] == sample_video_path
        assert result["file_size"] == 35000000
        assert result["file_size_mb"] == 35.0
        assert result["format"] == ".mp4"

    @patch('os.path.exists')
    @patch('os.stat')
    def test_validate_video_all_supported_formats(self, mock_stat, mock_exists, temp_video_dir):
        """Test validation with all supported formats."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=25000000)  # 25MB

        supported_formats = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv']

        for fmt in supported_formats:
            video_path = os.path.join(temp_video_dir, f"test{fmt}")
            processor = VideoProcessor(video_path)

            result = processor.validate_video()

            assert result["valid"] is True
            assert result["format"] == fmt

    @patch('os.path.exists')
    @patch('os.stat')
    def test_validate_video_file_size_calculation(self, mock_stat, mock_exists, sample_video_path):
        """Test accurate file size calculation."""
        mock_exists.return_value = True

        # Test various file sizes
        test_sizes = [
            (1000, 0.0),          # 1KB -> 0.0MB
            (1024 * 1024, 1.0),  # 1MB -> 1.0MB
            (25000000, 23.84),    # 25MB -> 23.84MB
            (35000000, 33.37),    # 35MB -> 33.37MB
        ]

        for bytes_size, expected_mb in test_sizes:
            mock_stat.return_value = Mock(st_size=bytes_size)
            processor = VideoProcessor(sample_video_path)

            result = processor.validate_video()

            assert result["valid"] is True
            assert result["file_size"] == bytes_size
            assert abs(result["file_size_mb"] - expected_mb) < 0.01

    @patch('os.path.exists')
    @patch('os.stat')
    def test_validate_video_case_insensitive_format(self, mock_stat, mock_exists, temp_video_dir):
        """Test format validation is case insensitive."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=20000000)

        test_cases = [
            ("test.MP4", ".mp4"),
            ("test.AVI", ".avi"),
            ("test.Mov", ".mov"),
            ("test.MKV", ".mkv"),
        ]

        for filename, expected_format in test_cases:
            video_path = os.path.join(temp_video_dir, filename)
            processor = VideoProcessor(video_path)

            result = processor.validate_video()

            assert result["valid"] is True
            assert result["format"] == expected_format

    @patch('os.path.exists')
    @patch('os.stat')
    def test_validate_video_path_handling(self, mock_stat, mock_exists):
        """Test validation with various path formats."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=30000000)

        test_paths = [
            "/absolute/path/video.mp4",
            "relative/path/video.mp4",
            "./video.mp4",
            "video.mp4",
        ]

        for video_path in test_paths:
            processor = VideoProcessor(video_path)
            result = processor.validate_video()

            assert result["valid"] is True
            assert result["file_path"] == str(Path(video_path))


@pytest.mark.unit
class TestVideoValidationEdgeCases:
    """Test edge cases for video validation."""

    def test_init_with_empty_path(self):
        """Test initialization with empty path."""
        processor = VideoProcessor("")
        assert processor.video_path == Path("")

    def test_init_with_none_path(self):
        """Test initialization with None path."""
        with pytest.raises(TypeError):
            VideoProcessor(None)

    @patch('os.path.exists')
    def test_validate_empty_filename(self, mock_exists):
        """Test validation with empty filename."""
        mock_exists.return_value = False

        processor = VideoProcessor("")
        result = processor.validate_video()

        assert result["valid"] is False
        assert "Video file not found" in result["error"]

    @patch('os.path.exists')
    @patch('os.stat')
    def test_validate_zero_byte_file(self, mock_stat, mock_exists, sample_video_path):
        """Test validation with zero-byte file."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=0)

        processor = VideoProcessor(sample_video_path)
        result = processor.validate_video()

        assert result["valid"] is True
        assert result["file_size"] == 0
        assert result["file_size_mb"] == 0.0

    @patch('os.path.exists')
    @patch('os.stat')
    def test_validate_very_large_file(self, mock_stat, mock_exists, sample_video_path):
        """Test validation with very large file."""
        mock_exists.return_value = True
        large_size = 5 * 1024 * 1024 * 1024  # 5GB
        mock_stat.return_value = Mock(st_size=large_size)

        processor = VideoProcessor(sample_video_path)
        result = processor.validate_video()

        assert result["valid"] is True
        assert result["file_size_mb"] == 5120.0  # 5GB in MB