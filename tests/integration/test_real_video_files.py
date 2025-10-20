"""
Integration tests using real video files.
Note: These tests require actual video files and should be run with care.
"""

import pytest
import os
import tempfile
from pathlib import Path

from video_processor import VideoProcessor


@pytest.mark.integration
@pytest.mark.slow
class TestRealVideoFiles:
    """Test with actual video files."""

    @pytest.fixture
    def real_video_files(self):
        """Fixture to provide paths to real video files if available."""
        # Check for common test video locations
        possible_locations = [
            "./tests/fixtures/sample_videos/",
            "~/Videos/test_videos/",
            "/tmp/test_videos/",
        ]

        video_files = []
        for location in possible_locations:
            path = Path(location).expanduser()
            if path.exists():
                for ext in ['.mp4', '.avi', '.mov', '.mkv']:
                    video_files.extend(path.glob(f"*{ext}"))

        return video_files

    def test_skip_if_no_real_videos(self):
        """Skip tests if no real video files are available."""
        pytest.skip("No real video files available for testing")

    @pytest.mark.skipif(not os.path.exists("./tests/fixtures/sample_videos/"),
                       reason="No sample videos directory")
    def test_real_video_validation(self, real_video_files):
        """Test validation with real video files."""
        if not real_video_files:
            pytest.skip("No real video files available")

        for video_file in real_video_files[:3]:  # Test max 3 files to save time
            processor = VideoProcessor(str(video_file))
            validation = processor.validate_video()

            # Basic validation should pass for existing files
            assert validation["valid"] is True
            assert validation["file_path"] == str(video_file)
            assert validation["file_size_mb"] > 0
            assert validation["format"] in ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv']

    @pytest.mark.skipif(not os.path.exists("./tests/fixtures/sample_videos/"),
                       reason="No sample videos directory")
    def test_real_video_metadata_extraction(self, real_video_files):
        """Test metadata extraction with real video files."""
        if not real_video_files:
            pytest.skip("No real video files available")

        # Test with one real video file
        video_file = real_video_files[0]
        processor = VideoProcessor(str(video_file))

        # Note: This test requires ffmpeg/ffprobe to be installed
        try:
            metadata = processor.get_video_metadata()

            # Should extract some basic metadata
            if "error" not in metadata:
                assert "duration_seconds" in metadata
                assert "duration_formatted" in metadata
                assert "format_name" in metadata

                # Duration should be reasonable
                if metadata["duration_seconds"]:
                    assert metadata["duration_seconds"] > 0
                    assert metadata["duration_seconds"] < 86400  # Less than 24 hours

        except (FileNotFoundError, ImportError):
            pytest.skip("ffmpeg/ffprobe not available")

    @pytest.mark.skipif(not os.path.exists("./tests/fixtures/sample_videos/"),
                       reason="No sample videos directory")
    def test_real_video_slicing(self, real_video_files):
        """Test slicing algorithm with real video files."""
        if not real_video_files:
            pytest.skip("No real video files available")

        # Test with one real video file
        video_file = real_video_files[0]
        processor = VideoProcessor(str(video_file))

        validation = processor.validate_video()
        if not validation["valid"]:
            pytest.skip(f"Invalid video file: {video_file}")

        # Test slicing calculation
        slices = processor.calculate_optimal_slices()

        assert len(slices) >= 1
        assert all("slice_number" in s for s in slices)
        assert all("estimated_size_mb" in s for s in slices)
        assert all("ffmpeg_cmd" in s for s in slices)

        # Verify size constraints
        for slice_info in slices:
            assert slice_info["estimated_size_mb"] < 18


@pytest.mark.integration
class TestMockRealVideoScenarios:
    """Test realistic scenarios without requiring real video files."""

    def test_create_test_video_file(self, temp_video_dir):
        """Create a mock video file for testing."""
        video_path = os.path.join(temp_video_dir, "test_video.mp4")

        # Create a larger file to simulate real video
        with open(video_path, 'wb') as f:
            f.write(b'\x00' * (10 * 1024 * 1024))  # 10MB of null bytes

        assert os.path.exists(video_path)
        assert os.path.getsize(video_path) == 10 * 1024 * 1024

        return video_path

    def test_mock_real_workflow(self, temp_video_dir):
        """Test workflow with mock real video file."""
        video_path = self.test_create_test_video_file(temp_video_dir)

        processor = VideoProcessor(video_path)

        # Basic validation should work
        validation = processor.validate_video()
        assert validation["valid"] is True
        assert validation["file_size_mb"] == 10.0

        # Slicing should work (no metadata available, will use fallback)
        slices = processor.calculate_optimal_slices()
        assert len(slices) == 1  # 10MB < 18MB, no slicing needed

        # Processing plan should be complete
        plan = processor.generate_processing_plan()
        assert plan["video_info"]["valid"] is True
        assert plan["processing_strategy"]["total_slices"] == 1

    def test_mock_large_video_workflow(self, temp_video_dir):
        """Test workflow with mock large video file."""
        video_path = os.path.join(temp_video_dir, "large_test_video.mp4")

        # Create a larger file (50MB)
        with open(video_path, 'wb') as f:
            f.write(b'\x00' * (50 * 1024 * 1024))

        processor = VideoProcessor(video_path)

        validation = processor.validate_video()
        assert validation["valid"] is True
        assert validation["file_size_mb"] == 50.0

        # Should require multiple slices
        slices = processor.calculate_optimal_slices()
        assert len(slices) >= 3  # 50MB / 18MB ≈ 3 slices

        # All slices should be under size limit
        for slice_info in slices:
            assert slice_info["estimated_size_mb"] < 18
            assert "ffmpeg_cmd" in slice_info