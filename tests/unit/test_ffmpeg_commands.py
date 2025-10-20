"""
Unit tests for FFmpeg command generation functionality.
"""

import pytest
from unittest.mock import patch
import os

from video_processor import VideoProcessor


@pytest.mark.unit
class TestFFmpegCommandGeneration:
    """Test FFmpeg command generation methods."""

    def test_generate_ffmpeg_command_full_video(self, video_processor):
        """Test FFmpeg command generation for full video."""
        start_seconds = 0
        end_seconds = -1  # Indicates full video

        command = video_processor._generate_ffmpeg_cmd(start_seconds, end_seconds)

        assert "ffmpeg" in command
        assert "-i" in command
        assert str(video_processor.video_path) in command
        assert "-c copy" in command
        assert command.endswith('.mp4"')

        # Should not have time-based arguments for full video
        assert "-ss" not in command
        assert "-t" not in command

    def test_generate_ffmpeg_command_slice(self, video_processor):
        """Test FFmpeg command generation for video slice."""
        start_seconds = 60.5
        end_seconds = 180.0

        command = video_processor._generate_ffmpeg_cmd(start_seconds, end_seconds)

        assert "ffmpeg" in command
        assert "-i" in command
        assert str(video_processor.video_path) in command
        assert "-c copy" in command
        assert command.endswith('.mp4"')

        # Should have time-based arguments for slice
        assert "-ss 60.50" in command
        assert "-t 119.50" in command  # 180.0 - 60.5 = 119.5

    def test_generate_ffmpeg_command_slice_timing_precision(self, video_processor):
        """Test FFmpeg command timing precision."""
        test_cases = [
            (0, 30, 30),
            (15.25, 45.75, 30.5),
            (60.333, 120.666, 60.333),
            (0.1, 0.9, 0.8),
        ]

        for start, end, expected_duration in test_cases:
            command = video_processor._generate_ffmpeg_cmd(start, end)

            # Check start time formatting
            assert f"-ss {start:.2f}" in command

            # Check duration calculation
            assert f"-t {expected_duration:.2f}" in command

    def test_get_slice_counter(self, video_processor):
        """Test slice counter functionality."""
        # Reset counter
        video_processor._slice_counter = 0

        # First call should return 1
        assert video_processor._get_slice_counter() == 1

        # Second call should return 2
        assert video_processor._get_slice_counter() == 2

        # Third call should return 3
        assert video_processor._get_slice_counter() == 3

    def test_get_slice_counter_persistence(self, video_processor):
        """Test that slice counter persists across calls."""
        # Get initial counter value
        initial_value = video_processor._get_slice_counter()
        second_value = video_processor._get_slice_counter()

        assert second_value == initial_value + 1

        # Counter should continue incrementing
        third_value = video_processor._get_slice_counter()
        assert third_value == initial_value + 2

    def test_generate_ffmpeg_command_unique_filenames(self, video_processor):
        """Test that generated commands create unique filenames."""
        command1 = video_processor._generate_ffmpeg_cmd(0, 60)
        command2 = video_processor._generate_ffmpeg_cmd(60, 120)

        # Commands should be different due to different slice numbers
        assert command1 != command2

        # Should contain different slice numbers
        assert "_slice_" in command1
        assert "_slice_" in command2

        # Extract slice numbers from commands
        slice1_num = command1.split("_slice_")[1].split(".mp4")[0]
        slice2_num = command2.split("_slice_")[1].split(".mp4")[0]

        assert int(slice1_num) < int(slice2_num)

    def test_generate_ffmpeg_command_special_characters_in_path(self):
        """Test FFmpeg command generation with special characters in path."""
        # Test path with spaces
        path_with_spaces = "/path with spaces/video file.mp4"
        processor = VideoProcessor(path_with_spaces)
        command = processor._generate_ffmpeg_cmd(0, 60)

        assert '"' in command  # Path should be quoted
        assert "/path with spaces/video file.mp4" in command

        # Test path with special characters
        path_with_special = "/path/with-special&chars/video_file.mp4"
        processor = VideoProcessor(path_with_special)
        command = processor._generate_ffmpeg_cmd(0, 60)

        assert '"' in command  # Path should be quoted
        assert path_with_special in command

    def test_generate_ffmpeg_command_very_long_path(self):
        """Test FFmpeg command generation with very long paths."""
        long_path = "/very/long/path/that/contains/many/directories/and/might/cause/issues/in/some/systems/video_file.mp4"
        processor = VideoProcessor(long_path)
        command = processor._generate_ffmpeg_cmd(0, 60)

        assert long_path in command
        assert "ffmpeg" in command
        assert "-c copy" in command

    @pytest.mark.parametrize("start,end,expected_duration", [
        (0, 10, 10),
        (5, 15, 10),
        (0, -1, None),  # Full video
        (30.5, 60.5, 30),
        (0, 0.5, 0.5),
        (100, 100.1, 0.1),
    ])
    def test_generate_ffmpeg_command_duration_calculation(self, video_processor, start, end, expected_duration):
        """Test FFmpeg command duration calculation for various inputs."""
        command = video_processor._generate_ffmpeg_cmd(start, end)

        if end == -1:
            # Full video - no duration argument
            assert "-t" not in command
        else:
            assert f"-t {expected_duration:.2f}" in command

    def test_generate_ffmpeg_command_zero_duration_slice(self, video_processor):
        """Test FFmpeg command generation for zero-duration slice."""
        start_seconds = 60
        end_seconds = 60  # Same time - zero duration

        command = video_processor._generate_ffmpeg_cmd(start_seconds, end_seconds)

        assert "ffmpeg" in command
        assert "-t 0.00" in command

    def test_generate_ffmpeg_command_negative_start(self, video_processor):
        """Test FFmpeg command generation with negative start time."""
        start_seconds = -5  # Invalid negative start
        end_seconds = 60

        command = video_processor._generate_ffmpeg_cmd(start_seconds, end_seconds)

        # Command should still be generated (validation happens elsewhere)
        assert "ffmpeg" in command
        assert "-ss -5.00" in command
        assert "-t 65.00" in command  # 60 - (-5) = 65


@pytest.mark.unit
class TestFFmpegCommandIntegration:
    """Test FFmpeg command generation integration with slicing."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_slices_contain_valid_ffmpeg_commands(self, mock_stat, mock_exists, mock_run,
                                                sample_video_path, mock_ffprobe_output):
        """Test that all slices contain valid FFmpeg commands."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=35000000)  # 35MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "1258"}], "format": {"duration": "1258"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        for slice_info in slices:
            assert "ffmpeg_cmd" in slice_info
            command = slice_info["ffmpeg_cmd"]

            # Basic FFmpeg command validation
            assert command.startswith("ffmpeg")
            assert "-i" in command
            assert str(sample_video_path) in command
            assert "-c copy" in command
            assert command.endswith('.mp4"')

            # Time validation
            if slice_info["end_time_seconds"] != -1:
                duration = slice_info["end_time_seconds"] - slice_info["start_time_seconds"]
                assert f"-t {duration:.2f}" in command

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_full_video_slice_command(self, mock_stat, mock_exists, mock_run,
                                    sample_video_path, mock_ffprobe_output):
        """Test FFmpeg command for full video slice."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=15000000)  # 15MB - no slicing needed

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "600"}], "format": {"duration": "600"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        assert len(slices) == 1
        command = slices[0]["ffmpeg_cmd"]

        # Full video command should not have time constraints
        assert "-ss" not in command
        assert "-t" not in command
        assert "-c copy" in command


@pytest.mark.unit
class TestFFmpegCommandEdgeCases:
    """Test edge cases for FFmpeg command generation."""

    def test_generate_ffmpeg_command_extremely_small_duration(self, video_processor):
        """Test FFmpeg command with extremely small duration."""
        start_seconds = 60
        end_seconds = 60.001  # 1 millisecond

        command = video_processor._generate_ffmpeg_cmd(start_seconds, end_seconds)

        assert "-t 0.00" in command  # Should be rounded to 2 decimal places

    def test_generate_ffmpeg_command_large_duration(self, video_processor):
        """Test FFmpeg command with large duration."""
        start_seconds = 0
        end_seconds = 7200  # 2 hours

        command = video_processor._generate_ffmpeg_cmd(start_seconds, end_seconds)

        assert "-t 7200.00" in command

    def test_generate_ffmpeg_command_fractional_seconds(self, video_processor):
        """Test FFmpeg command with fractional seconds."""
        start_seconds = 60.25
        end_seconds = 120.75

        command = video_processor._generate_ffmpeg_cmd(start_seconds, end_seconds)

        assert "-ss 60.25" in command
        assert "-t 60.50" in command

    def test_generate_ffmpeg_command_path_with_unicode(self):
        """Test FFmpeg command generation with Unicode characters in path."""
        unicode_path = "/path/with/üñíçødé/video_file.mp4"
        processor = VideoProcessor(unicode_path)
        command = processor._generate_ffmpeg_cmd(0, 60)

        assert unicode_path in command
        assert "ffmpeg" in command
        assert "-c copy" in command