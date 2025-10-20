"""
Unit tests for video slicing algorithm functionality.
"""

import pytest
from unittest.mock import patch, Mock

from video_processor import VideoProcessor


@pytest.mark.unit
class TestSlicingAlgorithm:
    """Test video slicing algorithm methods."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_small_video_no_slicing_needed(self, mock_stat, mock_exists, mock_run,
                                          sample_video_path, mock_ffprobe_output):
        """Test that small videos (<18MB) don't need slicing."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=15000000)  # 15MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "600"}], "format": {"duration": "600"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        assert len(slices) == 1
        assert slices[0]["slice_number"] == 1
        assert slices[0]["start_time_seconds"] == 0
        assert slices[0]["end_time_seconds"] == 600
        assert slices[0]["estimated_size_mb"] == 15.0
        assert "Full video" in slices[0]["description"]

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_medium_video_two_slices(self, mock_stat, mock_exists, mock_run,
                                    sample_video_path, mock_ffprobe_output):
        """Test medium videos (~33MB) require 2 slices."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=35000000)  # 35MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "1258"}], "format": {"duration": "1258"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        assert len(slices) == 2

        # Check first slice
        assert slices[0]["slice_number"] == 1
        assert slices[0]["start_time_seconds"] == 0
        assert slices[0]["end_time_seconds"] > 0
        assert slices[0]["estimated_size_mb"] < 18

        # Check second slice
        assert slices[1]["slice_number"] == 2
        assert slices[1]["start_time_seconds"] > 0
        assert slices[1]["end_time_seconds"] > slices[1]["start_time_seconds"]
        assert slices[1]["estimated_size_mb"] < 18

        # Check overlap (should be 5 seconds)
        overlap = slices[1]["start_time_seconds"] - slices[0]["end_time_seconds"]
        assert abs(overlap + 5) < 1  # Should be approximately -5 seconds overlap

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_large_video_multiple_slices(self, mock_stat, mock_exists, mock_run,
                                       sample_video_path, mock_ffprobe_output):
        """Test large videos (>36MB) require multiple slices."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=80000000)  # 80MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "3600"}], "format": {"duration": "3600"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        # 80MB / 18MB = 4.44 -> ceil(4.44) = 5, max(2, 5) = 5 slices
        assert len(slices) == 5

        # Check all slices are under size limit
        for slice_info in slices:
            assert slice_info["estimated_size_mb"] < 18
            assert slice_info["slice_number"] >= 1
            assert slice_info["start_time_seconds"] >= 0
            assert slice_info["end_time_seconds"] > slice_info["start_time_seconds"]

        # Check chronological order
        for i in range(len(slices) - 1):
            assert slices[i]["start_time_seconds"] < slices[i + 1]["start_time_seconds"]

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_boundary_conditions(self, mock_stat, mock_exists, mock_run,
                               sample_video_path, mock_ffprobe_output):
        """Test boundary conditions for slicing."""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "600"}], "format": {"duration": "600"}}'
        mock_run.return_value = mock_result

        # Test exactly 18MB
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=18000000)  # Exactly 18MB

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        assert len(slices) == 1  # Should not slice exactly at limit

        # Test just over 18MB
        mock_stat.return_value = Mock(st_size=18000001)  # Just over 18MB

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        assert len(slices) >= 2  # Should slice when over limit

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_fallback_slicing_no_duration(self, mock_stat, mock_exists, mock_run,
                                        sample_video_path):
        """Test fallback slicing when duration extraction fails."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=80000000)  # 80MB

        # Mock ffprobe failure
        mock_run.side_effect = Exception("ffprobe failed")

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        # Should use fallback algorithm
        assert len(slices) >= 2

        # Each slice should be 10 minutes (600 seconds) as fallback
        for slice_info in slices:
            duration = slice_info["end_time_seconds"] - slice_info["start_time_seconds"]
            assert abs(duration - 600) < 1
            assert "estimated" in slice_info["description"]

    def test_slicing_different_max_sizes(self, sample_video_path):
        """Test slicing with different maximum size limits."""
        # Mock validation for consistent testing
        mock_validation = {
            "valid": True,
            "file_size_mb": 50.0,
            "duration_seconds": 1200,
        }

        processor = VideoProcessor(sample_video_path)
        processor.validate_video = lambda: mock_validation

        # Test with different max sizes
        test_cases = [
            (10, 5),   # 50MB / 10MB = 5 slices
            (15, 4),   # 50MB / 15MB = 3.33 -> 4 slices
            (25, 2),   # 50MB / 25MB = 2 slices
            (60, 1),   # 50MB / 60MB = 0.83 -> 1 slice
        ]

        for max_size, expected_slices in test_cases:
            slices = processor.calculate_optimal_slices(max_slice_size_mb=max_size)
            assert len(slices) == expected_slices, f"Failed for max_size={max_size}"

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_slice_size_distribution(self, mock_stat, mock_exists, mock_run,
                                   sample_video_path, mock_ffprobe_output):
        """Test that slice sizes are evenly distributed."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=54000000)  # 54MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "1800"}], "format": {"duration": "1800"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        # Should be 3 slices: 54MB / 18MB = 3
        assert len(slices) == 3

        # Check that sizes are roughly equal
        sizes = [s["estimated_size_mb"] for s in slices]
        max_size = max(sizes)
        min_size = min(sizes)

        # Difference should be less than 1MB
        assert max_size - min_size < 1.0

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_invalid_video_no_slicing(self, mock_stat, mock_exists, sample_video_path):
        """Test that invalid videos return empty slice list."""
        mock_exists.return_value = False

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices()

        assert len(slices) == 0

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_slice_descriptions_formatting(self, mock_stat, mock_exists, mock_run,
                                         sample_video_path, mock_ffprobe_output):
        """Test that slice descriptions are properly formatted."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=35000000)  # 35MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "1258"}], "format": {"duration": "1258"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        for slice_info in slices:
            description = slice_info["description"]
            assert "Slice" in description
            assert "~" in description  # Should contain estimated size
            assert "MB" in description
            assert ":" in description  # Should contain time format

            # Check time formatting
            start_time = slice_info["start_time_formatted"]
            end_time = slice_info["end_time_formatted"]
            assert start_time.count(":") == 2  # HH:MM:SS format
            assert end_time.count(":") == 2


@pytest.mark.unit
class TestSlicingAlgorithmEdgeCases:
    """Test edge cases for slicing algorithm."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_very_short_video(self, mock_stat, mock_exists, mock_run,
                            sample_video_path, mock_ffprobe_output):
        """Test slicing with very short video."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=25000000)  # 25MB, short duration

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "30"}], "format": {"duration": "30"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        # Even with large file, short duration should result in reasonable slices
        assert len(slices) == 2

        # Check that slice durations make sense
        for slice_info in slices:
            duration = slice_info["end_time_seconds"] - slice_info["start_time_seconds"]
            assert 0 < duration <= 35  # Should be reasonable for 30-second video

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_very_long_video(self, mock_stat, mock_exists, mock_run,
                           sample_video_path, mock_ffprobe_output):
        """Test slicing with very long video."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=100000000)  # 100MB, long duration

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "7200"}], "format": {"duration": "7200"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        # Should be 6 slices: 100MB / 18MB = 5.55 -> 6 slices
        assert len(slices) == 6

        # Check that all slices have reasonable durations
        for slice_info in slices:
            duration = slice_info["end_time_seconds"] - slice_info["start_time_seconds"]
            assert 1000 < duration < 1500  # Should be around 20 minutes each