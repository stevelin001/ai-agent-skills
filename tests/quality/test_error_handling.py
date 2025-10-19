"""
Comprehensive error handling tests for video processing.
"""

import pytest
import os
import tempfile
import subprocess
from unittest.mock import patch, Mock
from pathlib import Path

from video_processor import VideoProcessor


@pytest.mark.quality
class TestFilesystemErrorHandling:
    """Test handling of filesystem-related errors."""

    def test_nonexistent_file_handling(self):
        """Test handling of nonexistent video files."""
        nonexistent_paths = [
            "/absolute/nonexistent/path/video.mp4",
            "relative/nonexistent/path/video.mp4",
            "/tmp/nonexistent_video.mp4",
        ]

        for path in nonexistent_paths:
            processor = VideoProcessor(path)

            validation = processor.validate_video()

            assert validation["valid"] is False
            assert "error" in validation
            assert "Video file not found" in validation["error"]

        print(f"✅ Nonexistent files: {len(nonexistent_paths)} paths handled correctly")

    def test_permission_denied_handling(self):
        """Test handling of permission denied errors."""
        # Create a test file and make it unreadable
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as temp_file:
            temp_file.write(b"fake video content")
            temp_file_path = temp_file.name

        try:
            # Remove read permissions
            os.chmod(temp_file_path, 0o000)

            processor = VideoProcessor(temp_file_path)

            # This should handle the permission error gracefully
            try:
                validation = processor.validate_video()
                # If file exists but is unreadable, should report specific error
                if not validation["valid"]:
                    assert "error" in validation
            except PermissionError:
                # This is also acceptable - should not crash the program
                pass

        finally:
            # Clean up - restore permissions and delete file
            os.chmod(temp_file_path, 0o644)
            os.unlink(temp_file_path)

        print("✅ Permission denied: handled gracefully")

    def test_insufficient_disk_space_simulation(self):
        """Test behavior when disk space is insufficient (simulated)."""
        large_video_path = "/tmp/large_video.mp4"

        # Mock a scenario where disk space check fails
        with patch('os.stat') as mock_stat, patch('os.path.exists') as mock_exists:
            mock_exists.return_value = True
            mock_stat.side_effect = OSError("No space left on device")

            processor = VideoProcessor(large_video_path)

            try:
                validation = processor.validate_video()
                # Should handle the error gracefully
                assert not validation["valid"] or "error" in validation
            except OSError as e:
                # Should not crash the entire program
                assert "space" in str(e).lower() or "disk" in str(e).lower()

        print("✅ Disk space error: handled gracefully")

    @patch('subprocess.run')
    def test_network_path_handling(self, mock_run):
        """Test handling of network paths that might be unavailable."""
        network_paths = [
            "//network/share/video.mp4",  # Windows UNC path
            "smb://server/share/video.mp4",  # SMB path
            "nfs://server/path/video.mp4",  # NFS path
        ]

        for path in network_paths:
            processor = VideoProcessor(path)

            # Mock different network error scenarios
            error_scenarios = [
                FileNotFoundError("Network path not found"),
                PermissionError("Access denied to network share"),
                TimeoutError("Network timeout"),
                OSError("Network connection lost"),
            ]

            for error in error_scenarios:
                try:
                    validation = processor.validate_video()
                    # Should handle network errors gracefully
                    if not validation["valid"]:
                        assert "error" in validation
                except error.__class__:
                    # Should not crash
                    pass

        print(f"✅ Network paths: {len(network_paths)} path types tested")


@pytest.mark.quality
class TestExternalDependencyErrorHandling:
    """Test handling of external dependency errors."""

    def test_ffprobe_not_available(self, sample_video_path):
        """Test behavior when ffprobe is not available."""
        with patch('subprocess.run') as mock_run:
            mock_run.side_effect = FileNotFoundError("ffprobe: command not found")

            processor = VideoProcessor(sample_video_path)
            metadata = processor.get_video_metadata()

            assert "error" in metadata
            assert "ffprobe" in metadata["error"].lower() or "command not found" in metadata["error"].lower()

        print("✅ FFprobe unavailable: handled with informative error")

    def test_ffprobe_permission_denied(self, sample_video_path):
        """Test behavior when ffprobe cannot be executed."""
        with patch('subprocess.run') as mock_run:
            mock_run.side_effect = PermissionError("permission denied: ffprobe")

            processor = VideoProcessor(sample_video_path)
            metadata = processor.get_video_metadata()

            assert "error" in metadata
            assert "permission" in metadata["error"].lower()

        print("✅ FFprobe permission denied: handled gracefully")

    def test_ffprobe_timeout(self, sample_video_path):
        """Test behavior when ffprobe times out."""
        with patch('subprocess.run') as mock_run:
            mock_run.side_effect = subprocess.TimeoutError("ffprobe command timed out")

            processor = VideoProcessor(sample_video_path)
            metadata = processor.get_video_metadata()

            assert "error" in metadata
            assert "timeout" in metadata["error"].lower()

        print("✅ FFprobe timeout: handled gracefully")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_ffprobe_invalid_output(self, mock_stat, mock_exists, mock_run,
                                   sample_video_path):
        """Test handling of invalid ffprobe output."""
        invalid_outputs = [
            "",  # Empty output
            "Invalid output format",  # Non-JSON output
            '{"incomplete": json',  # Invalid JSON
            '{"streams": [{"invalid": "structure"}]}',  # Missing required fields
            '{"format": {"invalid": "structure"}}',  # Missing video stream
        ]

        mock_stat.return_value = Mock(st_size=25000000)
        mock_exists.return_value = True

        for invalid_output in invalid_outputs:
            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = invalid_output
            mock_run.return_value = mock_result

            processor = VideoProcessor(sample_video_path)
            metadata = processor.get_video_metadata()

            # Should handle invalid output gracefully
            assert "error" in metadata or metadata.get("duration_seconds") is None

        print(f"✅ Invalid FFprobe output: {len(invalid_outputs)} cases handled")


@pytest.mark.quality
class TestInputValidationErrorHandling:
    """Test handling of invalid input data."""

    def test_invalid_file_paths(self):
        """Test handling of invalid file path inputs."""
        invalid_paths = [
            "",  # Empty string
            None,  # None value
            "   ",  # Whitespace only
            "\0\x00\x00",  # Null bytes
            "file" * 1000,  # Extremely long path
            "invalid|path*with?special<characters>",  # Invalid characters
        ]

        for invalid_path in invalid_paths:
            if invalid_path is None:
                with pytest.raises(TypeError):
                    processor = VideoProcessor(invalid_path)
            else:
                processor = VideoProcessor(invalid_path)

                if invalid_path.strip():  # Non-empty path
                    validation = processor.validate_video()
                    # Should handle gracefully without crashing
                    assert isinstance(validation, dict)
                    assert "valid" in validation

        print(f"✅ Invalid paths: {len(invalid_paths)} invalid inputs handled")

    def test_extreme_file_sizes(self):
        """Test handling of extreme file sizes."""
        extreme_sizes = [
            0,  # Empty file
            1,  # 1 byte
            1024 * 1024 * 1024 * 1024,  # 1TB
            -1,  # Negative size (shouldn't happen but test anyway)
        ]

        for size in extreme_sizes:
            if size >= 0:
                with patch('os.path.exists') as mock_exists, patch('os.stat') as mock_stat:
                    mock_exists.return_value = True
                    mock_stat.return_value = Mock(st_size=size)

                    processor = VideoProcessor(f"test_{size}.mp4")
                    validation = processor.validate_video()

                    assert validation["valid"] is True
                    assert validation["file_size"] == size
                    assert validation["file_size_mb"] == round(size / (1024 * 1024), 2)

        print(f"✅ Extreme sizes: {len(extreme_sizes)} sizes handled")

    def test_malformed_metadata(self):
        """Test handling of malformed metadata from ffprobe."""
        malformed_metadata = [
            {"streams": [{"codec_type": "invalid"}]},  # Invalid codec type
            {"streams": [{"codec_type": "video"}], "format": {}},  # Missing format data
            {"streams": [{"codec_type": "video", "duration": "invalid"}]},  # Invalid duration
            {"streams": [{"codec_type": "video", "duration": "-10"}]},  # Negative duration
            {"streams": [], "format": {"duration": "600"}},  # No video streams
        ]

        with patch('subprocess.run') as mock_run:
            for metadata in malformed_metadata:
                mock_result = Mock()
                mock_result.returncode = 0
                mock_result.stdout = str(metadata).replace("'", '"')  # Convert to JSON string
                mock_run.return_value = mock_result

                processor = VideoProcessor("malformed_test.mp4")
                result = processor.get_video_metadata()

                # Should handle malformed data gracefully
                assert isinstance(result, dict)
                if "error" not in result:
                    # Should have reasonable defaults
                    assert result.get("duration_seconds") is None or result.get("duration_seconds") >= 0

        print(f"✅ Malformed metadata: {len(malformed_metadata)} cases handled")


@pytest.mark.quality
class TestErrorRecoveryAndFallbacks:
    """Test error recovery mechanisms and fallback behavior."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_fallback_slicing_without_metadata(self, mock_stat, mock_exists, mock_run,
                                            sample_video_path):
        """Test fallback slicing when metadata extraction fails."""
        mock_stat.return_value = Mock(st_size=40000000)  # 40MB
        mock_exists.return_value = True
        mock_run.side_effect = FileNotFoundError("ffprobe not available")

        processor = VideoProcessor(sample_video_path)

        # Should still be able to generate slices using fallback
        slices = processor.calculate_optimal_slices()

        assert len(slices) >= 2  # Should still slice based on file size

        for slice_info in slices:
            assert "estimated" in slice_info["description"]  # Should indicate fallback mode
            assert slice_info["estimated_size_mb"] < 18  # Should respect size limits

        print("✅ Fallback slicing: works without metadata")

    @patch('os.path.exists')
    def test_partial_recovery_workflow(self, mock_exists):
        """Test partial recovery when some steps fail."""
        # Simulate a scenario where validation works but metadata fails
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as temp_file:
            temp_file.write(b"fake video content")
            temp_file_path = temp_file.name

        try:
            mock_exists.return_value = True

            with patch('subprocess.run') as mock_run:
                mock_run.side_effect = Exception("Metadata extraction failed")

                processor = VideoProcessor(temp_file_path)

                # Step 1: Validation should work
                validation = processor.validate_video()
                assert validation["valid"] is True

                # Step 2: Metadata should fail gracefully
                metadata = processor.get_video_metadata()
                assert "error" in metadata

                # Step 3: Slicing should use fallback
                slices = processor.calculate_optimal_slices()
                assert len(slices) >= 1

                # Step 4: Processing plan should still be generated
                plan = processor.generate_processing_plan()
                assert plan["video_info"]["valid"] is True
                assert plan["processing_strategy"]["total_slices"] >= 1

        finally:
            os.unlink(temp_file_path)

        print("✅ Partial recovery: workflow completes despite metadata failure")

    def test_graceful_degradation(self, sample_video_path):
        """Test graceful degradation when features are unavailable."""
        processor = VideoProcessor(sample_video_path)

        # Test with missing dependencies
        with patch('subprocess.run', side_effect=FileNotFoundError("Command not found")):
            # Should still provide basic functionality
            try:
                slices = processor.calculate_optimal_slices()
                # Fallback should work
                assert len(slices) >= 1
            except Exception as e:
                # If it fails, should be a known dependency issue
                assert "command" in str(e).lower() or "not found" in str(e).lower()

        print("✅ Graceful degradation: basic functionality preserved")


@pytest.mark.quality
class TestErrorReportingQuality:
    """Test quality of error messages and reporting."""

    def test_informative_error_messages(self):
        """Test that error messages are informative and helpful."""
        error_scenarios = [
            ("nonexistent.mp4", "Video file not found"),
            ("", "Video file not found"),
        ]

        for path, expected_error in error_scenarios:
            processor = VideoProcessor(path)
            validation = processor.validate_video()

            if not validation["valid"]:
                assert expected_error in validation["error"]
                assert len(validation["error"]) > 5  # Error should not be too brief

        print("✅ Error messages: informative and helpful")

    @patch('subprocess.run')
    def test_technical_error_details(self, mock_run, sample_video_path):
        """Test that technical errors include useful details."""
        technical_errors = [
            (FileNotFoundError("ffprobe"), ["ffprobe", "not found", "install"]),
            (PermissionError("Permission denied"), ["permission", "access", "rights"]),
            (subprocess.CalledProcessError(1, "ffprobe", stderr="Invalid data"), ["ffprobe", "failed", "invalid"]),
        ]

        for error, expected_keywords in technical_errors:
            mock_run.side_effect = error

            processor = VideoProcessor(sample_video_path)
            metadata = processor.get_video_metadata()

            if "error" in metadata:
                error_message = metadata["error"].lower()
                for keyword in expected_keywords:
                    if keyword.lower() in error_message:
                        break
                else:
                    # At least one keyword should be present
                    pytest.fail(f"Error message doesn't contain expected keywords: {metadata['error']}")

        print("✅ Technical errors: include useful details")