import pytest

from detection.detector import SuspiciousActivityDetector
from models.detectation import DetectionResult
from models.event import Event


@pytest.fixture
def event_data():
    return {
        "timestamp": "2026-12-21T18:30:00Z",
        "ip": "192.168.1.10",
        "port": 8080,
        "method": "GET",
        "path": "/admin",
        "user_agent": "curl/8.0",
    }


@pytest.fixture
def detector():
    return SuspiciousActivityDetector()


@pytest.mark.parametrize(
    ("path", "expected_rule", "expected_severity"),
    [
        ("/admin", "admin_panel_access", "medium"),
        ("/.env", "env_file_access", "high"),
        ("/etc/passwd", "sensitive_file_access", "critical"),
        ("/wp-login.php", "wordpress_login_access", "high"),
    ],
)
def test_detect_returns_detection_result_for_monitored_path(
    detector, event_data, path, expected_rule, expected_severity
):
    event_data["path"] = path
    event = Event(**event_data)

    result = detector.detect(event)

    assert isinstance(result, DetectionResult)
    assert result.event == event
    assert result.rule == expected_rule
    assert result.severity == expected_severity
    assert result.description == f"Request matched monitored path '{path}'."


def test_detect_matches_path_with_query_string(detector, event_data):
    event_data["path"] = "/.env?download=true"
    event = Event(**event_data)

    result = detector.detect(event)

    assert isinstance(result, DetectionResult)
    assert result.rule == "env_file_access"
    assert result.event.path == "/.env?download=true"
    assert result.description == "Request matched monitored path '/.env'."


@pytest.mark.parametrize("path", ["/", "/administrator", "/wp-login.php/"])
def test_detect_returns_none_for_unmonitored_path(detector, event_data, path):
    event_data["path"] = path
    event = Event(**event_data)

    assert detector.detect(event) is None
