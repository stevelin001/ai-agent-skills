"""
Quality tests for video slice generation and validation.
"""

import pytest
import re
from unittest.mock import patch, Mock

from video_processor import VideoProcessor


@pytest.mark.quality
class TestSliceSizeValidation:
    """Test that generated slices meet size constraints."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_all_slices_under_20mb_limit(self, mock_stat, mock_exists, mock_run,
                                        sample_video_path):
        """Test that all generated slices are under 20MB limit."""
        # Test various file sizes
        test_sizes = [15, 25, 35, 50, 80, 100, 200]  # MB

        for size_mb in test_sizes:
            mock_stat.return_value = Mock(st_size=size_mb * 1024 * 1024)
            mock_exists.return_value = True

            # Adjust duration based on size
            duration_seconds = size_mb * 30  # 30 seconds per MB

            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{duration_seconds}"}}], "format": {{"duration": "{duration_seconds}"}}}}'
            mock_run.return_value = mock_result

            processor = VideoProcessor(f"test_{size_mb}mb.mp4")
            slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

            # All slices should be under 18MB (2MB buffer)
            for slice_info in slices:
                assert slice_info["estimated_size_mb"] < 18, f"Slice {slice_info['slice_number']} exceeds 18MB limit"

            print(f"✅ {size_mb}MB file: {len(slices)} slices, all under 18MB")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_slice_size_distribution_quality(self, mock_stat, mock_exists, mock_run,
                                           sample_video_path):
        """Test that slice sizes are evenly distributed."""
        test_file_size_mb = 72  # Should result in 4 slices of ~18MB each
        mock_stat.return_value = Mock(st_size=test_file_size_mb * 1024 * 1024)
        mock_exists.return_value = True

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "2160"}], "format": {"duration": "2160"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor("distribution_test.mp4")
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        assert len(slices) == 4, f"Expected 4 slices, got {len(slices)}"

        slice_sizes = [s["estimated_size_mb"] for s in slices]
        max_size = max(slice_sizes)
        min_size = min(slice_sizes)

        # Sizes should be relatively balanced (within 20% of each other)
        size_variance = (max_size - min_size) / max_size
        assert size_variance < 0.2, f"Slice sizes too unbalanced: {slice_sizes}"

        print(f"✅ Slice size distribution: {slice_sizes} (variance: {size_variance:.1%})")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_boundary_size_handling(self, mock_stat, mock_exists, mock_run,
                                   sample_video_path):
        """Test handling of files at size boundaries."""
        # Test files at critical boundaries
        boundary_tests = [
            (18, 1, "Exactly 18MB - should not slice"),
            (18.1, 2, "Just over 18MB - should slice"),
            (36, 2, "Exactly 2x 18MB - should slice"),
            (36.1, 3, "Just over 2x 18MB - should slice"),
        ]

        for size_mb, expected_min_slices, description in boundary_tests:
            mock_stat.return_value = Mock(st_size=size_mb * 1024 * 1024)
            mock_exists.return_value = True

            duration_seconds = int(size_mb * 30)

            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{duration_seconds}"}}], "format": {{"duration": "{duration_seconds}"}}}}'
            mock_run.return_value = mock_result

            processor = VideoProcessor(f"boundary_test_{size_mb}mb.mp4")
            slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

            assert len(slices) >= expected_min_slices, f"{description}: expected at least {expected_min_slices} slices, got {len(slices)}"

            # All slices should still be under limit
            for slice_info in slices:
                assert slice_info["estimated_size_mb"] <= 18.5, f"Boundary test failed: slice {slice_info['slice_number']} is {slice_info['estimated_size_mb']}MB"

            print(f"✅ {description}: {len(slices)} slices")


@pytest.mark.quality
class TestContentIntegrity:
    """Test that slices maintain content integrity."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_complete_timeline_coverage(self, mock_stat, mock_exists, mock_run,
                                      sample_video_path):
        """Test that slices provide complete timeline coverage."""
        test_duration = 1800  # 30 minutes
        test_size_mb = 60

        mock_stat.return_value = Mock(st_size=test_size_mb * 1024 * 1024)
        mock_exists.return_value = True

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{test_duration}"}}], "format": {{"duration": "{test_duration}"}}}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor("coverage_test.mp4")
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        # Check timeline coverage
        assert slices[0]["start_time_seconds"] == 0, "First slice should start at 0"
        assert slices[-1]["end_time_seconds"] >= test_duration, f"Last slice should cover end of video (end: {slices[-1]['end_time_seconds']}, duration: {test_duration})"

        # Check for gaps between slices
        for i in range(len(slices) - 1):
            current_end = slices[i]["end_time_seconds"]
            next_start = slices[i + 1]["start_time_seconds"]

            # Should have overlap (next_start should be before current_end)
            overlap = current_end - next_start
            assert overlap >= 4, f"Insufficient overlap between slices {i+1} and {i+2}: {overlap:.1f}s"
            assert overlap <= 6, f"Excessive overlap between slices {i+1} and {i+2}: {overlap:.1f}s"

        print(f"✅ Timeline coverage: {len(slices)} slices cover {test_duration}s with proper overlaps")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_chronological_order(self, mock_stat, mock_exists, mock_run,
                               sample_video_path):
        """Test that slices are in chronological order."""
        test_duration = 1200  # 20 minutes
        test_size_mb = 45

        mock_stat.return_value = Mock(st_size=test_size_mb * 1024 * 1024)
        mock_exists.return_value = True

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{test_duration}"}}], "format": {{"duration": "{test_duration}"}}}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor("chronological_test.mp4")
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        # Verify chronological order
        for i in range(len(slices)):
            assert slices[i]["slice_number"] == i + 1, f"Slice number mismatch: expected {i+1}, got {slices[i]['slice_number']}"

            if i > 0:
                assert slices[i]["start_time_seconds"] > slices[i-1]["start_time_seconds"], f"Slice {i+1} starts before slice {i}"
                assert slices[i]["end_time_seconds"] > slices[i-1]["end_time_seconds"], f"Slice {i+1} ends before slice {i}"

        print(f"✅ Chronological order: {len(slices)} slices in correct order")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_duration_consistency(self, mock_stat, mock_exists, mock_run,
                                sample_video_path):
        """Test that total duration of slices matches video duration."""
        test_cases = [
            {"duration": 600, "size_mb": 20, "name": "Short video"},
            {"duration": 1800, "size_mb": 40, "name": "Medium video"},
            {"duration": 3600, "size_mb": 80, "name": "Long video"},
        ]

        for case in test_cases:
            mock_stat.return_value = Mock(st_size=case["size_mb"] * 1024 * 1024)
            mock_exists.return_value = True

            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{case["duration"]}"}}], "format": {{"duration": "{case["duration"]}"}}}}'
            mock_run.return_value = mock_result

            processor = VideoProcessor(f"duration_test_{case['name'].lower().replace(' ', '_')}.mp4")
            slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

            # Calculate total covered duration (accounting for overlaps)
            total_duration = slices[-1]["end_time_seconds"] - slices[0]["start_time_seconds"]

            # Should be close to original duration (within 10% tolerance)
            tolerance = case["duration"] * 0.1
            assert abs(total_duration - case["duration"]) <= tolerance, f"Duration mismatch for {case['name']}: expected {case['duration']}, got {total_duration}"

            print(f"✅ {case['name']}: duration {case['duration']}s → {total_duration:.0f}s covered")


@pytest.mark.quality
class TestFFmpegCommandQuality:
    """Test quality of generated FFmpeg commands."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_ffmpeg_command_validity(self, mock_stat, mock_exists, mock_run,
                                   sample_video_path):
        """Test that generated FFmpeg commands are valid."""
        mock_stat.return_value = Mock(st_size=40000000)  # 40MB
        mock_exists.return_value = True

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "1200"}], "format": {"duration": "1200"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor("ffmpeg_quality_test.mp4")
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)

        ffmpeg_pattern = r'ffmpeg -ss [\d.]+ -i "[^"]+" -t [\d.]+ -c copy "[^"]+\.mp4"'

        for slice_info in slices:
            command = slice_info["ffmpeg_cmd"]

            # Check basic FFmpeg command structure
            assert command.startswith("ffmpeg"), f"Command should start with ffmpeg: {command}"
            assert "-i" in command, f"Command should contain -i flag: {command}"
            assert "-c copy" in command, f"Command should contain -c copy: {command}"
            assert command.endswith('.mp4"'), f"Command should end with .mp4: {command}"

            # Check time arguments
            assert "-ss " in command, f"Command should contain start time: {command}"
            assert "-t " in command, f"Command should contain duration: {command}"

            # Check regex match
            assert re.match(ffmpeg_pattern, command), f"Command doesn't match expected pattern: {command}"

            # Check time formatting
            time_match = re.search(r'-ss ([\d.]+)', command)
            duration_match = re.search(r'-t ([\d.]+)', command)

            assert time_match, f"Start time not found in command: {command}"
            assert duration_match, f"Duration not found in command: {command}"

            start_time = float(time_match.group(1))
            duration = float(duration_match.group(1))

            assert start_time >= 0, f"Start time should be non-negative: {start_time}"
            assert duration > 0, f"Duration should be positive: {duration}"

        print(f"✅ FFmpeg commands: {len(slices)} valid commands generated")

    def test_ffmpeg_command_special_characters(self):
        """Test FFmpeg commands with special characters in paths."""
        problematic_paths = [
            "/path with spaces/video file.mp4",
            "/path/with-special&chars/video_file.mp4",
            "/path/with(parentheses)/video_file.mp4",
            "/path/with'quotes/video_file.mp4",
            "/path/with$ymbols/video_file.mp4",
        ]

        for path in problematic_paths:
            processor = VideoProcessor(path)
            command = processor._generate_ffmpeg_cmd(0, 60)

            # Path should be properly quoted
            assert f'"{path}"' in command, f"Path not properly quoted in command: {command}"

            # Command should be syntactically correct
            assert command.startswith("ffmpeg")
            assert "-c copy" in command

        print(f"✅ Special characters: {len(problematic_paths)} problematic paths handled correctly")

    def test_ffmpeg_command_time_precision(self):
        """Test FFmpeg command time precision."""
        test_cases = [
            (0, 30.5, "30.50"),
            (15.123, 45.678, "30.56"),
            (60.001, 120.999, "61.00"),
        ]

        for start, end, expected_duration in test_cases:
            processor = VideoProcessor("precision_test.mp4")
            command = processor._generate_ffmpeg_cmd(start, end)

            # Check time formatting precision
            assert f"-ss {start:.2f}" in command, f"Start time not formatted correctly: {command}"
            assert f"-t {expected_duration}" in command, f"Duration not formatted correctly: {command}"

        print("✅ Time precision: all time values properly formatted to 2 decimal places")


@pytest.mark.quality
class TestErrorHandlingQuality:
    """Test quality of error handling."""

    def test_invalid_path_handling(self):
        """Test handling of invalid file paths."""
        invalid_paths = [
            "",  # Empty path
            "/nonexistent/path/video.mp4",  # Non-existent file
            "/dev/null/video.mp4",  # Invalid location
            "relative/path/video.mp4",  # Relative path (might not exist)
        ]

        for path in invalid_paths:
            processor = VideoProcessor(path)

            try:
                validation = processor.validate_video()
                # If validation succeeds, file might exist
                if validation["valid"]:
                    print(f"Path exists and is valid: {path}")
                else:
                    # Should have informative error message
                    assert "error" in validation, f"Should have error message for invalid path: {path}"
                    assert len(validation["error"]) > 0, f"Error message should not be empty: {path}"
            except Exception as e:
                # Should not crash with unhandled exception
                assert isinstance(e, (FileNotFoundError, OSError, ValueError)), f"Unexpected exception type for {path}: {type(e)}"

        print(f"✅ Invalid paths: {len(invalid_paths)} invalid paths handled gracefully")

    @patch('subprocess.run')
    def test_ffprobe_error_handling(self, mock_run, sample_video_path):
        """Test handling of ffprobe errors."""
        error_scenarios = [
            (FileNotFoundError("ffprobe not found"), "ffprobe not installed"),
            (subprocess.CalledProcessError(1, "ffprobe", stderr="Invalid data"), "ffprobe command failed"),
            (TimeoutError("ffprobe timeout"), "ffprobe command timeout"),
        ]

        for error, description in error_scenarios:
            mock_run.side_effect = error

            processor = VideoProcessor(sample_video_path)
            metadata = processor.get_video_metadata()

            # Should handle error gracefully
            assert "error" in metadata, f"Should have error for {description}"
            assert len(metadata["error"]) > 0, f"Error message should not be empty for {description}"

        print(f"✅ FFprobe errors: {len(error_scenarios)} error scenarios handled correctly")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_corrupted_metadata_handling(self, mock_stat, mock_exists, mock_run,
                                       sample_video_path):
        """Test handling of corrupted or invalid metadata."""
        corrupted_outputs = [
            "invalid json output",
            '{"streams": []}',  # Empty streams
            '{"format": {}}',  # Empty format
            '{"incomplete": "json"',  # Incomplete JSON
            '',  # Empty output
        ]

        mock_stat.return_value = Mock(st_size=25000000)
        mock_exists.return_value = True

        for corrupted_output in corrupted_outputs:
            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = corrupted_output
            mock_run.return_value = mock_result

            processor = VideoProcessor(sample_video_path)

            try:
                metadata = processor.get_video_metadata()
                # If metadata extraction succeeds, it should handle corruption gracefully
                if "error" in metadata:
                    assert len(metadata["error"]) > 0
                else:
                    # Should have default values
                    assert "duration_seconds" in metadata
            except Exception as e:
                # Should not crash
                assert isinstance(e, (ValueError, json.JSONDecodeError)), f"Unexpected exception: {type(e)}"

        print(f"✅ Corrupted metadata: {len(corrupted_outputs)} corruption scenarios handled")