"""
Integration tests for end-to-end video processing workflow.
"""

import pytest
import json
import tempfile
import os
from pathlib import Path
from unittest.mock import patch, Mock

from video_processor import VideoProcessor


@pytest.mark.integration
class TestEndToEndWorkflow:
    """Test complete video processing workflow."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_complete_workflow_small_video(self, mock_stat, mock_exists, mock_run,
                                         temp_video_dir, mock_ffprobe_output):
        """Test complete workflow with small video (no slicing needed)."""
        # Setup test video file
        video_path = os.path.join(temp_video_dir, "small_video.mp4")
        Path(video_path).touch()  # Create empty file

        # Mock file system operations
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=15000000)  # 15MB

        # Mock ffprobe output
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(mock_ffprobe_output)
        mock_run.return_value = mock_result

        # Execute workflow
        processor = VideoProcessor(video_path)

        # Step 1: Validate video
        validation = processor.validate_video()
        assert validation["valid"] is True
        assert validation["file_size_mb"] == 15.0

        # Step 2: Extract metadata
        metadata = processor.get_video_metadata()
        assert metadata["duration_seconds"] == 1258.5
        assert "error" not in metadata

        # Step 3: Calculate slices
        slices = processor.calculate_optimal_slices()
        assert len(slices) == 1  # No slicing needed

        # Step 4: Generate processing plan
        plan = processor.generate_processing_plan()
        assert plan["video_info"]["valid"] is True
        assert plan["processing_strategy"]["total_slices"] == 1
        assert "output_format" in plan

        # Verify complete workflow data consistency
        assert validation["file_size_mb"] == plan["video_info"]["file_size_mb"]
        assert slices[0]["estimated_size_mb"] == validation["file_size_mb"]

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_complete_workflow_medium_video(self, mock_stat, mock_exists, mock_run,
                                          temp_video_dir, mock_ffprobe_output):
        """Test complete workflow with medium video (requires slicing)."""
        # Setup test video file
        video_path = os.path.join(temp_video_dir, "medium_video.mp4")
        Path(video_path).touch()

        # Mock file system operations
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=35000000)  # 35MB

        # Mock ffprobe output
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(mock_ffprobe_output)
        mock_run.return_value = mock_result

        # Execute workflow
        processor = VideoProcessor(video_path)

        # Step 1: Validate video
        validation = processor.validate_video()
        assert validation["valid"] is True
        assert validation["file_size_mb"] == 35.0

        # Step 2: Extract metadata
        metadata = processor.get_video_metadata()
        assert metadata["duration_seconds"] == 1258.5

        # Step 3: Calculate slices
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)
        assert len(slices) == 2  # Should require 2 slices

        # Step 4: Generate processing plan
        plan = processor.generate_processing_plan()
        assert plan["processing_strategy"]["total_slices"] == 2

        # Verify slice consistency
        total_estimated_size = sum(s["estimated_size_mb"] for s in slices)
        assert abs(total_estimated_size - validation["file_size_mb"]) < 1.0

        # Verify FFmpeg commands are generated
        for slice_info in slices:
            assert "ffmpeg_cmd" in slice_info
            assert "ffmpeg" in slice_info["ffmpeg_cmd"]
            assert "-c copy" in slice_info["ffmpeg_cmd"]

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_complete_workflow_large_video(self, mock_stat, mock_exists, mock_run,
                                         temp_video_dir, mock_ffprobe_output):
        """Test complete workflow with large video (requires multiple slices)."""
        # Setup test video file
        video_path = os.path.join(temp_video_dir, "large_video.mp4")
        Path(video_path).touch()

        # Mock file system operations
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=80000000)  # 80MB

        # Mock ffprobe output for 1-hour video
        large_video_output = {
            "streams": [
                {
                    "codec_type": "video",
                    "duration": "3600"
                }
            ],
            "format": {
                "format_name": "mp4",
                "duration": "3600",
                "size": "80000000"
            }
        }

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(large_video_output)
        mock_run.return_value = mock_result

        # Execute workflow
        processor = VideoProcessor(video_path)

        # Step 1: Validate video
        validation = processor.validate_video()
        assert validation["valid"] is True
        assert validation["file_size_mb"] == 80.0

        # Step 2: Extract metadata
        metadata = processor.get_video_metadata()
        assert metadata["duration_seconds"] == 3600

        # Step 3: Calculate slices
        slices = processor.calculate_optimal_slices(max_slice_size_mb=18)
        assert len(slices) == 5  # 80MB / 18MB = 4.44 -> 5 slices

        # Step 4: Generate processing plan
        plan = processor.generate_processing_plan()
        assert plan["processing_strategy"]["total_slices"] == 5

        # Verify all slices are within limits
        for slice_info in slices:
            assert slice_info["estimated_size_mb"] < 18
            assert slice_info["start_time_seconds"] < slice_info["end_time_seconds"]
            assert "ffmpeg_cmd" in slice_info

        # Verify chronological ordering
        for i in range(len(slices) - 1):
            assert slices[i]["start_time_seconds"] < slices[i + 1]["start_time_seconds"]
            assert slices[i]["end_time_seconds"] > slices[i + 1]["start_time_seconds"] - 10  # 5s overlap + tolerance


@pytest.mark.integration
class TestWorkflowWithRealScenarios:
    """Test workflow with realistic video processing scenarios."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_claude_sdk_presentation_scenario(self, mock_stat, mock_exists, mock_run,
                                           temp_video_dir):
        """Test processing of Claude Code SDK presentation (original test case)."""
        # Setup the exact scenario from the original test case
        video_path = os.path.join(temp_video_dir, "claude_sdk_presentation.mp4")
        Path(video_path).touch()

        # Mock the exact characteristics: 33.37MB, 20:58 duration
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=35000000)  # 33.37MB

        mock_presentation_output = {
            "streams": [
                {
                    "codec_type": "video",
                    "duration": "1258"
                }
            ],
            "format": {
                "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
                "duration": "1258",
                "size": "35000000",
                "bit_rate": "1400000"
            }
        }

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(mock_presentation_output)
        mock_run.return_value = mock_result

        # Execute workflow
        processor = VideoProcessor(video_path)
        plan = processor.generate_processing_plan()

        # Verify optimization: should be 2 slices instead of original 7
        assert plan["processing_strategy"]["total_slices"] == 2

        slices = plan["processing_strategy"]["slices"]
        assert len(slices) == 2

        # Verify slice sizes are under 20MB limit
        for slice_info in slices:
            assert slice_info["estimated_size_mb"] < 18
            assert "ffmpeg_cmd" in slice_info

        # Verify total content coverage
        total_duration = slices[-1]["end_time_seconds"] - slices[0]["start_time_seconds"]
        assert total_duration >= 1250  # Should cover most of the 1258 seconds

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_various_video_formats(self, mock_stat, mock_exists, mock_run,
                                 temp_video_dir):
        """Test workflow with different video formats."""
        formats = ['.mp4', '.avi', '.mov', '.mkv']

        for fmt in formats:
            video_path = os.path.join(temp_video_dir, f"test_video{fmt}")
            Path(video_path).touch()

            mock_exists.return_value = True
            mock_stat.return_value = Mock(st_size=25000000)  # 25MB

            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = json.dumps({
                "streams": [{"codec_type": "video", "duration": "900"}],
                "format": {"duration": "900", "size": "25000000"}
            })
            mock_run.return_value = mock_result

            processor = VideoProcessor(video_path)
            validation = processor.validate_video()

            assert validation["valid"] is True
            assert validation["format"] == fmt

            # Processing should work the same regardless of format
            slices = processor.calculate_optimal_slices()
            assert len(slices) >= 1

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_workflow_error_recovery(self, mock_stat, mock_exists, mock_run,
                                   temp_video_dir):
        """Test workflow error recovery mechanisms."""
        video_path = os.path.join(temp_video_dir, "test_video.mp4")
        Path(video_path).touch()

        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=30000000)  # 30MB

        # Simulate ffprobe failure
        mock_run.side_effect = FileNotFoundError("ffprobe not found")

        processor = VideoProcessor(video_path)

        # Validation should still work
        validation = processor.validate_video()
        assert validation["valid"] is True

        # Metadata extraction should fail gracefully
        metadata = processor.get_video_metadata()
        assert "error" in metadata

        # Slicing should use fallback mechanism
        slices = processor.calculate_optimal_slices()
        assert len(slices) >= 2

        # Should indicate fallback mode
        for slice_info in slices:
            assert "estimated" in slice_info["description"]

        # Processing plan should still be generated
        plan = processor.generate_processing_plan()
        assert plan["video_info"]["valid"] is True
        assert plan["processing_strategy"]["total_slices"] >= 1


@pytest.mark.integration
class TestWorkflowDataConsistency:
    """Test data consistency across the workflow."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_consistent_file_sizes_across_workflow(self, mock_stat, mock_exists, mock_run,
                                                temp_video_dir, mock_ffprobe_output):
        """Test that file sizes remain consistent across workflow steps."""
        video_path = os.path.join(temp_video_dir, "consistency_test.mp4")
        Path(video_path).touch()

        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=45000000)  # 45MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(mock_ffprobe_output)
        mock_run.return_value = mock_result

        processor = VideoProcessor(video_path)

        # Get data from different workflow steps
        validation = processor.validate_video()
        metadata = processor.get_video_metadata()
        slices = processor.calculate_optimal_slices()
        plan = processor.generate_processing_plan()

        # Verify file size consistency
        assert validation["file_size_mb"] == 45.0
        assert validation["file_size_mb"] == plan["video_info"]["file_size_mb"]

        # Verify slice size totals
        total_slice_size = sum(s["estimated_size_mb"] for s in slices)
        assert abs(total_slice_size - validation["file_size_mb"]) < 2.0  # Allow small tolerance

        # Verify metadata consistency
        if "error" not in metadata:
            assert metadata["duration_seconds"] is not None
            # Total slice duration should approximately match video duration
            total_duration = slices[-1]["end_time_seconds"] - slices[0]["start_time_seconds"]
            assert abs(total_duration - metadata["duration_seconds"]) < 30  # Allow small tolerance

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_slice_counter_consistency(self, mock_stat, mock_exists, mock_run,
                                     temp_video_dir, mock_ffprobe_output):
        """Test that slice counter remains consistent."""
        video_path = os.path.join(temp_video_dir, "counter_test.mp4")
        Path(video_path).touch()

        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=50000000)  # 50MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(mock_ffprobe_output)
        mock_run.return_value = mock_result

        processor = VideoProcessor(video_path)

        # Reset counter
        processor._slice_counter = 0

        # Generate slices
        slices = processor.calculate_optimal_slices()
        assert len(slices) >= 2

        # Verify unique slice numbers in commands
        slice_numbers = []
        for slice_info in slices:
            command = slice_info["ffmpeg_cmd"]
            if "_slice_" in command:
                slice_num = command.split("_slice_")[1].split(".mp4")[0]
                slice_numbers.append(int(slice_num))

        # Should have unique consecutive numbers
        assert len(set(slice_numbers)) == len(slice_numbers)
        assert slice_numbers == list(range(1, len(slice_numbers) + 1))


@pytest.mark.integration
class TestWorkflowPerformance:
    """Test workflow performance characteristics."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_workflow_execution_time(self, mock_stat, mock_exists, mock_run,
                                   temp_video_dir, mock_ffprobe_output):
        """Test that workflow executes within reasonable time."""
        import time

        video_path = os.path.join(temp_video_dir, "performance_test.mp4")
        Path(video_path).touch()

        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=40000000)  # 40MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps(mock_ffprobe_output)
        mock_run.return_value = mock_result

        processor = VideoProcessor(video_path)

        # Measure execution time
        start_time = time.time()
        plan = processor.generate_processing_plan()
        end_time = time.time()

        execution_time = end_time - start_time

        # Should complete within 1 second (it's mostly computation, no actual video processing)
        assert execution_time < 1.0

        # Verify plan is complete
        assert plan["video_info"]["valid"] is True
        assert plan["processing_strategy"]["total_slices"] >= 1
        assert "output_format" in plan