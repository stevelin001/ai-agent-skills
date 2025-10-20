"""
Stress tests for video processing under extreme conditions.
"""

import pytest
import time
import threading
import concurrent.futures
from unittest.mock import patch, Mock

from video_processor import VideoProcessor


@pytest.mark.performance
@pytest.mark.slow
class TestStressConditions:
    """Test video processing under stress conditions."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_very_large_file_handling(self, mock_stat, mock_exists, mock_run):
        """Test handling of very large video files."""
        # Test with extremely large file (2GB)
        very_large_size = 2 * 1024 * 1024 * 1024  # 2GB
        long_duration = 7200  # 2 hours

        mock_stat.return_value = Mock(st_size=very_large_size)
        mock_exists.return_value = True

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{long_duration}"}}], "format": {{"duration": "{long_duration}"}}}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor("very_large_video.mp4")

        start_time = time.time()
        slices = processor.calculate_optimal_slices()
        end_time = time.time()

        execution_time = end_time - start_time

        # Should still complete in reasonable time
        assert execution_time < 1.0  # Should complete in <1 second

        # Should calculate reasonable number of slices
        expected_slices = max(2, very_large_size / (18 * 1024 * 1024))  # Based on 18MB limit
        assert len(slices) == int(expected_slices)

        # All slices should be under size limit
        for slice_info in slices:
            assert slice_info["estimated_size_mb"] < 18

        print(f"Very large file (2GB): {len(slices)} slices, {execution_time:.3f}s processing time")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_extremely_long_video(self, mock_stat, mock_exists, mock_run):
        """Test handling of extremely long videos."""
        # Test with very long duration (24 hours)
        long_duration = 24 * 60 * 60  # 24 hours in seconds
        large_size = 500 * 1024 * 1024  # 500MB

        mock_stat.return_value = Mock(st_size=large_size)
        mock_exists.return_value = True

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{long_duration}"}}], "format": {{"duration": "{long_duration}"}}}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor("extremely_long_video.mp4")

        start_time = time.time()
        slices = processor.calculate_optimal_slices()
        end_time = time.time()

        execution_time = end_time - start_time

        # Should still complete quickly
        assert execution_time < 0.5

        # Should handle long duration gracefully
        for slice_info in slices:
            duration = slice_info["end_time_seconds"] - slice_info["start_time_seconds"]
            assert duration > 0
            assert slice_info["estimated_size_mb"] < 18

        print(f"Extremely long video (24h): {len(slices)} slices, {execution_time:.3f}s processing time")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_batch_processing_performance(self, mock_stat, mock_exists, mock_run):
        """Test performance when processing multiple videos."""
        # Simulate processing 20 different videos
        batch_size = 20
        video_configs = [
            {"size_mb": 20 + i * 5, "duration": 600 + i * 120}  # Varying sizes and durations
            for i in range(batch_size)
        ]

        def process_video(config, index):
            mock_stat.return_value = Mock(st_size=config["size_mb"] * 1024 * 1024)
            mock_exists.return_value = True

            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{config["duration"]}"}}], "format": {{"duration": "{config["duration"]}"}}}}'
            mock_run.return_value = mock_result

            processor = VideoProcessor(f"batch_video_{index}.mp4")
            return processor.calculate_optimal_slices()

        # Test sequential processing
        start_time = time.time()
        sequential_results = []
        for i, config in enumerate(video_configs):
            slices = process_video(config, i)
            sequential_results.append(len(slices))
        sequential_time = time.time() - start_time

        # Test parallel processing
        start_time = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            parallel_results = list(executor.map(
                lambda args: process_video(*args),
                [(config, i) for i, config in enumerate(video_configs)]
            ))
        parallel_time = time.time() - start_time

        # Both should complete
        assert len(sequential_results) == batch_size
        assert len(parallel_results) == batch_size

        # Results should be identical
        assert sequential_results == [len(result) for result in parallel_results]

        print(f"Batch processing ({batch_size} videos):")
        print(f"  Sequential: {sequential_time:.3f}s")
        print(f"  Parallel: {parallel_time:.3f}s")
        print(f"  Speedup: {sequential_time/parallel_time:.1f}x")

        # Sequential processing should complete in reasonable time
        assert sequential_time < batch_size * 0.1  # <100ms per video

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_memory_usage_under_stress(self, mock_stat, mock_exists, mock_run):
        """Test memory usage during intensive processing."""
        import psutil
        import gc

        # Get baseline memory
        process = psutil.Process()
        baseline_memory = process.memory_info().rss / 1024 / 1024

        # Process many videos sequentially
        for i in range(100):
            size_mb = 30 + (i % 20) * 5  # Vary sizes
            duration = 900 + (i % 10) * 180  # Vary durations

            mock_stat.return_value = Mock(st_size=size_mb * 1024 * 1024)
            mock_exists.return_value = True

            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{duration}"}}], "format": {{"duration": "{duration}"}}}}'
            mock_run.return_value = mock_result

            processor = VideoProcessor(f"stress_test_video_{i}.mp4")
            slices = processor.calculate_optimal_slices()

            # Force garbage collection periodically
            if i % 10 == 0:
                gc.collect()

            # Monitor memory usage
            current_memory = process.memory_info().rss / 1024 / 1024
            memory_increase = current_memory - baseline_memory

            # Memory usage should not grow excessively
            assert memory_increase < 100  # Should not use more than 100MB additional memory

        final_memory = process.memory_info().rss / 1024 / 1024
        total_memory_increase = final_memory - baseline_memory

        print(f"Memory usage after 100 videos: +{total_memory_increase:.1f}MB")
        assert total_memory_increase < 50  # Should not leak significant memory

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_concurrent_access(self, mock_stat, mock_exists, mock_run):
        """Test thread safety under concurrent access."""
        shared_processor = VideoProcessor("concurrent_test.mp4")

        def worker_function(worker_id):
            size_mb = 30 + worker_id * 10
            duration = 600 + worker_id * 120

            mock_stat.return_value = Mock(st_size=size_mb * 1024 * 1024)
            mock_exists.return_value = True

            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{duration}"}}], "format": {{"duration": "{duration}"}}}}'
            mock_run.return_value = mock_result

            processor = VideoProcessor(f"concurrent_video_{worker_id}.mp4")
            slices = processor.calculate_optimal_slices()
            return len(slices)

        # Run multiple threads concurrently
        num_threads = 10
        with concurrent.futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
            futures = [executor.submit(worker_function, i) for i in range(num_threads)]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]

        # All threads should complete successfully
        assert len(results) == num_threads
        assert all(isinstance(result, int) and result > 0 for result in results)

        print(f"Concurrent access test ({num_threads} threads): All completed successfully")


@pytest.mark.performance
@pytest.mark.slow
class TestErrorRecoveryStress:
    """Test error recovery under stress conditions."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_intermittent_ffprobe_failures(self, mock_stat, mock_exists, mock_run):
        """Test handling of intermittent ffprobe failures."""
        failure_rate = 0.3  # 30% failure rate

        def mock_ffprobe_with_failures(*args, **kwargs):
            import random
            if random.random() < failure_rate:
                raise FileNotFoundError("ffprobe temporarily unavailable")
            else:
                mock_result = Mock()
                mock_result.returncode = 0
                mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "600"}], "format": {"duration": "600"}}'
                return mock_result

        mock_run.side_effect = mock_ffprobe_with_failures
        mock_stat.return_value = Mock(st_size=25000000)
        mock_exists.return_value = True

        successful_processing = 0
        total_attempts = 20

        for i in range(total_attempts):
            processor = VideoProcessor(f"failure_test_video_{i}.mp4")

            try:
                slices = processor.calculate_optimal_slices()
                if len(slices) > 0:
                    successful_processing += 1
            except Exception as e:
                print(f"Processing failed for video {i}: {e}")

        success_rate = successful_processing / total_attempts
        print(f"Success rate with {failure_rate*100:.0f}% ffprobe failures: {success_rate*100:.0f}%")

        # Should handle failures gracefully
        assert success_rate > 0.5  # At least 50% success rate despite failures

    @patch('os.path.exists')
    @patch('os.stat')
    def test_mixed_valid_invalid_files(self, mock_stat, mock_exists):
        """Test processing mixed valid and invalid files."""
        valid_files = 0
        invalid_files = 0

        # Mock file existence to be random
        def mock_exists_random(path):
            import random
            return random.random() > 0.3  # 70% files exist

        mock_exists.side_effect = mock_exists_random

        # Test with multiple file paths
        for i in range(50):
            mock_stat.return_value = Mock(st_size=25000000)

            processor = VideoProcessor(f"mixed_test_video_{i}.mp4")
            validation = processor.validate_video()

            if validation["valid"]:
                valid_files += 1
            else:
                invalid_files += 1

        print(f"Mixed file test: {valid_files} valid, {invalid_files} invalid")

        # Should handle mixed files without crashing
        assert valid_files + invalid_files == 50
        assert valid_files > 0  # Some files should be valid
        assert invalid_files > 0  # Some files should be invalid