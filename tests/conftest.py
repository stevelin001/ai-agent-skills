"""
pytest configuration and fixtures for Video Knowledge Analyzer tests.
"""

import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, patch
import sys

# Add the skill script path to sys.path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '.claude', 'skills', 'video_knowledge_analyzer', 'scripts'))

from video_processor import VideoProcessor

@pytest.fixture
def temp_video_dir():
    """Create a temporary directory for test video files."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)

@pytest.fixture
def sample_video_path(temp_video_dir):
    """Create a sample video file path for testing."""
    video_path = temp_video_dir / "test_video.mp4"
    # Create an empty file (in real tests, you'd use actual video files)
    video_path.touch()
    return str(video_path)

@pytest.fixture
def video_processor(sample_video_path):
    """Create a VideoProcessor instance for testing."""
    return VideoProcessor(sample_video_path)

@pytest.fixture
def mock_metadata():
    """Mock video metadata for testing."""
    return {
        "duration_seconds": 1258,  # 20:58
        "duration_formatted": "00:20:58",
        "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
        "bit_rate": "1400000",
        "size": "35000000"
    }

@pytest.fixture
def mock_validation_data():
    """Mock video validation data."""
    return {
        "valid": True,
        "file_path": "/mock/test_video.mp4",
        "file_size": 35000000,  # 35MB
        "file_size_mb": 35.0,
        "format": ".mp4",
        "duration_seconds": 1258,
        "duration_formatted": "00:20:58"
    }

@pytest.fixture
def large_video_data():
    """Mock large video data for testing."""
    return {
        "valid": True,
        "file_path": "/mock/large_video.mp4",
        "file_size": 80000000,  # 80MB
        "file_size_mb": 80.0,
        "format": ".mp4",
        "duration_seconds": 3600,  # 1 hour
        "duration_formatted": "01:00:00"
    }

@pytest.fixture
def small_video_data():
    """Mock small video data for testing."""
    return {
        "valid": True,
        "file_path": "/mock/small_video.mp4",
        "file_size": 15000000,  # 15MB
        "file_size_mb": 15.0,
        "format": ".mp4",
        "duration_seconds": 600,  # 10 minutes
        "duration_formatted": "00:10:00"
    }

@pytest.fixture
def mock_ffprobe_output():
    """Mock ffprobe JSON output."""
    return {
        "streams": [
            {
                "codec_type": "video",
                "duration": "1258.5",
                "width": 1920,
                "height": 1080
            },
            {
                "codec_type": "audio",
                "duration": "1258.5"
            }
        ],
        "format": {
            "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
            "duration": "1258.5",
            "size": "35000000",
            "bit_rate": "1400000"
        }
    }

def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "performance: mark test as a performance test"
    )
    config.addinivalue_line(
        "markers", "quality: mark test as a quality test"
    )

@pytest.fixture
def mock_subprocess_run():
    """Mock subprocess.run for ffprobe calls."""
    with patch('subprocess.run') as mock_run:
        yield mock_run

@pytest.fixture
def mock_os_stat():
    """Mock os.stat for file size checks."""
    with patch('os.stat') as mock_stat:
        yield mock_stat