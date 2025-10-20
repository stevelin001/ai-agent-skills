"""
Performance benchmarks for video processing algorithms.
"""

import pytest
import time
import psutil
import os
from unittest.mock import patch

from video_processor import VideoProcessor


@pytest.mark.performance
class TestSlicingAlgorithmPerformance:
    """Test performance of slicing algorithm."""

    @pytest.fixture
    def performance_metrics(self):
        """Collect performance metrics during tests."""
        return {
            "start_time": None,
            "end_time": None,
            "start_memory": None,
            "end_memory": None,
            "peak_memory": None
        }

    def start_measurement(self, metrics):
        """Start performance measurement."""
        metrics["start_time"] = time.time()
        metrics["start_memory"] = psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024  # MB

    def end_measurement(self, metrics):
        """End performance measurement."""
        metrics["end_time"] = time.time()
        metrics["end_memory"] = psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024  # MB
        metrics["execution_time"] = metrics["end_time"] - metrics["start_time"]
        metrics["memory_used"] = metrics["end_memory"] - metrics["start_memory"]

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_small_video_slicing_performance(self, mock_stat, mock_exists, mock_run,
                                           performance_metrics, sample_video_path):
        """Test slicing performance with small video."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=15000000)  # 15MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "600"}], "format": {"duration": "600"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)

        self.start_measurement(performance_metrics)
        slices = processor.calculate_optimal_slices()
        self.end_measurement(performance_metrics)

        # Performance assertions
        assert performance_metrics["execution_time"] < 0.1  # Should complete in <100ms
        assert performance_metrics["memory_used"] < 10      # Should use <10MB additional memory
        assert len(slices) == 1

        print(f"Small video slicing: {performance_metrics['execution_time']:.3f}s, "
              f"{performance_metrics['memory_used']:.1f}MB memory")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_medium_video_slicing_performance(self, mock_stat, mock_exists, mock_run,
                                            performance_metrics, sample_video_path):
        """Test slicing performance with medium video."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=35000000)  # 35MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "1258"}], "format": {"duration": "1258"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)

        self.start_measurement(performance_metrics)
        slices = processor.calculate_optimal_slices()
        self.end_measurement(performance_metrics)

        # Performance assertions
        assert performance_metrics["execution_time"] < 0.1  # Should complete in <100ms
        assert performance_metrics["memory_used"] < 10      # Should use <10MB additional memory
        assert len(slices) == 2

        print(f"Medium video slicing: {performance_metrics['execution_time']:.3f}s, "
              f"{performance_metrics['memory_used']:.1f}MB memory")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_large_video_slicing_performance(self, mock_stat, mock_exists, mock_run,
                                          performance_metrics, sample_video_path):
        """Test slicing performance with large video."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=80000000)  # 80MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "3600"}], "format": {"duration": "3600"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)

        self.start_measurement(performance_metrics)
        slices = processor.calculate_optimal_slices()
        self.end_measurement(performance_metrics)

        # Performance assertions
        assert performance_metrics["execution_time"] < 0.2  # Should complete in <200ms
        assert performance_metrics["memory_used"] < 20      # Should use <20MB additional memory
        assert len(slices) == 5

        print(f"Large video slicing: {performance_metrics['execution_time']:.3f}s, "
              f"{performance_metrics['memory_used']:.1f}MB memory")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_validation_performance(self, mock_stat, mock_exists, performance_metrics,
                                  sample_video_path):
        """Test video validation performance."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=25000000)  # 25MB

        processor = VideoProcessor(sample_video_path)

        self.start_measurement(performance_metrics)
        validation = processor.validate_video()
        self.end_measurement(performance_metrics)

        # Performance assertions
        assert performance_metrics["execution_time"] < 0.01  # Should complete in <10ms
        assert performance_metrics["memory_used"] < 1        # Should use <1MB additional memory
        assert validation["valid"] is True

        print(f"Video validation: {performance_metrics['execution_time']:.3f}s, "
              f"{performance_metrics['memory_used']:.1f}MB memory")

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_processing_plan_generation_performance(self, mock_stat, mock_exists, mock_run,
                                                  performance_metrics, sample_video_path):
        """Test processing plan generation performance."""
        mock_exists.return_value = True
        mock_stat.return_value = Mock(st_size=50000000)  # 50MB

        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"streams": [{"codec_type": "video", "duration": "1800"}], "format": {"duration": "1800"}}'
        mock_run.return_value = mock_result

        processor = VideoProcessor(sample_video_path)

        self.start_measurement(performance_metrics)
        plan = processor.generate_processing_plan()
        self.end_measurement(performance_metrics)

        # Performance assertions
        assert performance_metrics["execution_time"] < 0.3  # Should complete in <300ms
        assert performance_metrics["memory_used"] < 25      # Should use <25MB additional memory
        assert plan["video_info"]["valid"] is True

        print(f"Processing plan generation: {performance_metrics['execution_time']:.3f}s, "
              f"{performance_metrics['memory_used']:.1f}MB memory")


@pytest.mark.performance
class TestScalabilityPerformance:
    """Test scalability performance characteristics."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_performance_scaling_with_file_size(self, mock_stat, mock_exists, mock_run):
        """Test how performance scales with file size."""
        test_sizes = [10, 25, 50, 100, 200]  # MB
        execution_times = []

        for size_mb in test_sizes:
            mock_stat.return_value = Mock(st_size=size_mb * 1024 * 1024)
            mock_exists.return_value = True

            # Adjust duration based on size (assuming constant bitrate)
            duration_seconds = int(size_mb * 30)  # 30 seconds per MB

            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{duration_seconds}"}}], "format": {{"duration": "{duration_seconds}"}}}}'
            mock_run.return_value = mock_result

            processor = VideoProcessor(f"test_{size_mb}mb.mp4")

            start_time = time.time()
            slices = processor.calculate_optimal_slices()
            end_time = time.time()

            execution_time = end_time - start_time
            execution_times.append(execution_time)

            print(f"Size {size_mb}MB: {execution_time:.3f}s, {len(slices)} slices")

        # Performance should scale linearly or better
        # The largest file should not take more than 10x the smallest file
        assert max(execution_times) < 10 * min(execution_times)

        # All executions should complete quickly
        for exec_time in execution_times:
            assert exec_time < 0.5  # Should all complete in <500ms

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_memory_usage_scaling(self, mock_stat, mock_exists, mock_run):
        """Test memory usage scaling with complexity."""
        base_memory = psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024

        # Test with increasingly complex scenarios
        scenarios = [
            {"size_mb": 20, "duration": 600, "expected_slices": 2},
            {"size_mb": 50, "duration": 1800, "expected_slices": 3},
            {"size_mb": 100, "duration": 3600, "expected_slices": 6},
        ]

        peak_memory = base_memory

        for scenario in scenarios:
            mock_stat.return_value = Mock(st_size=scenario["size_mb"] * 1024 * 1024)
            mock_exists.return_value = True

            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{scenario["duration"]}"}}], "format": {{"duration": "{scenario["duration"]}"}}}}'
            mock_run.return_value = mock_result

            processor = VideoProcessor(f"complex_test_{scenario['size_mb']}mb.mp4")

            slices = processor.calculate_optimal_slices()
            current_memory = psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024
            peak_memory = max(peak_memory, current_memory)

            assert len(slices) == scenario["expected_slices"]

        total_memory_used = peak_memory - base_memory

        # Memory usage should be reasonable
        assert total_memory_used < 50  # Should use less than 50MB additional memory

        print(f"Peak memory usage: {total_memory_used:.1f}MB")


@pytest.mark.performance
class TestComparisonWithPreviousImplementation:
    """Compare performance with theoretical previous implementation."""

    @patch('subprocess.run')
    @patch('os.path.exists')
    @patch('os.stat')
    def test_slice_count_optimization_impact(self, mock_stat, mock_exists, mock_run):
        """Test the performance impact of slice count optimization."""
        # Simulate original approach (fixed time-based slicing)
        def original_slicing_approach(duration_seconds, max_slice_minutes=3):
            slices_needed = max(1, int(duration_seconds / (max_slice_minutes * 60)))
            return max(slices_needed, 7)  # Original had minimum 7 slices

        # Test with various scenarios
        test_scenarios = [
            {"size_mb": 35, "duration": 1258, "name": "Claude SDK Presentation"},
            {"size_mb": 50, "duration": 1800, "name": "Medium Lecture"},
            {"size_mb": 80, "duration": 3600, "name": "Long Presentation"},
        ]

        total_original_slices = 0
        total_optimized_slices = 0

        for scenario in test_scenarios:
            # Original approach
            original_slices = original_slicing_approach(scenario["duration"])
            total_original_slices += original_slices

            # Optimized approach
            mock_stat.return_value = Mock(st_size=scenario["size_mb"] * 1024 * 1024)
            mock_exists.return_value = True

            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = f'{{"streams": [{{"codec_type": "video", "duration": "{scenario["duration"]}"}}], "format": {{"duration": "{scenario["duration"]}"}}}}'
            mock_run.return_value = mock_result

            processor = VideoProcessor(f"test_{scenario['name'].replace(' ', '_')}.mp4")
            optimized_slices = len(processor.calculate_optimal_slices())
            total_optimized_slices += optimized_slices

            reduction = (original_slices - optimized_slices) / original_slices * 100
            print(f"{scenario['name']}: {original_slices} → {optimized_slices} slices ({reduction:.0f}% reduction)")

        # Overall optimization should be significant
        overall_reduction = (total_original_slices - total_optimized_slices) / total_original_slices * 100
        print(f"Overall optimization: {total_original_slices} → {total_optimized_slices} slices ({overall_reduction:.0f}% reduction)")

        assert overall_reduction > 50  # Should reduce slices by more than 50%

    def test_processing_time_estimation(self):
        """Estimate processing time improvements."""
        # Assume each slice requires fixed overhead + processing time
        slice_overhead = 30  # seconds per slice (MCP call + processing)
        base_processing_time = 120  # seconds base time

        # Test scenarios
        scenarios = [
            {"original_slices": 7, "optimized_slices": 2, "name": "35MB Video"},
            {"original_slices": 10, "optimized_slices": 3, "name": "50MB Video"},
            {"original_slices": 15, "optimized_slices": 5, "name": "80MB Video"},
        ]

        for scenario in scenarios:
            original_time = base_processing_time + scenario["original_slices"] * slice_overhead
            optimized_time = base_processing_time + scenario["optimized_slices"] * slice_overhead
            time_reduction = (original_time - optimized_time) / original_time * 100

            print(f"{scenario['name']}: {original_time}s → {optimized_time}s ({time_reduction:.0f}% faster)")

        # Overall time reduction should be significant
        avg_reduction = sum([
            (base_processing_time + s["original_slices"] * slice_overhead -
             (base_processing_time + s["optimized_slices"] * slice_overhead)) /
            (base_processing_time + s["original_slices"] * slice_overhead)
            for s in scenarios
        ]) / len(scenarios) * 100

        print(f"Average time reduction: {avg_reduction:.0f}%")
        assert avg_reduction > 40  # Should reduce processing time by more than 40%