import pytest
from pydantic import ValidationError

from analyzer.src.models.detectation import (
    MAX_DESCRIPTION_LENGTH,
    MAX_RULE_LENGTH,
    DetectionResult,
)


@pytest.fixture
def valid_event_data():
    return {
        "timestamp": "2026-12-21T18:30:00Z",
        "ip": "192.168.1.10",
        "port": 8080,
        "method": "POST",
        "path": "/login",
        "user_agent": "curl/8.0",
        "body": '{"user":"sample"}',
    }


@pytest.fixture
def valid_detection_data(valid_event_data):
    return {
        "ip": valid_event_data["ip"],
        "event": valid_event_data,
        "rule": "suspicious_login",
        "severity": "medium",
        "description": "Repeated failed login attempts",
    }


def test_detection_result_accepts_valid_nested_event(valid_detection_data):
    result = DetectionResult(**valid_detection_data)

    assert result.event.ip == valid_detection_data["event"]["ip"]
    assert result.rule == "suspicious_login"
    assert result.severity == "medium"
    assert result.description == "Repeated failed login attempts"


def test_detection_result_requires_event(valid_detection_data):
    valid_detection_data.pop("event")

    with pytest.raises(ValidationError, match="event"):
        DetectionResult(**valid_detection_data)


def test_detection_result_rejects_null_event(valid_detection_data):
    valid_detection_data["event"] = None

    with pytest.raises(ValidationError, match="event"):
        DetectionResult(**valid_detection_data)


@pytest.mark.parametrize("severity", ["low", "medium", "high", "critical"])
def test_detection_result_accepts_supported_severities(
    valid_detection_data, severity
):
    valid_detection_data["severity"] = severity

    result = DetectionResult(**valid_detection_data)

    assert result.severity == severity


def test_detection_result_normalizes_severity(valid_detection_data):
    valid_detection_data["severity"] = " HIGH "

    result = DetectionResult(**valid_detection_data)

    assert result.severity == "high"


@pytest.mark.parametrize("severity", ["", " ", "info", "urgent"])
def test_detection_result_rejects_unsupported_severity(
    valid_detection_data, severity
):
    valid_detection_data["severity"] = severity

    with pytest.raises(ValidationError, match="Severity must be one of"):
        DetectionResult(**valid_detection_data)


def test_detection_result_strips_rule_whitespace(valid_detection_data):
    valid_detection_data["rule"] = " suspicious_login "

    result = DetectionResult(**valid_detection_data)

    assert result.rule == "suspicious_login"


@pytest.mark.parametrize(
    "rule",
    ["", " ", "Suspicious_Login", "suspicious-login", "9suspicious_login"],
)
def test_detection_result_rejects_invalid_rule(valid_detection_data, rule):
    valid_detection_data["rule"] = rule

    with pytest.raises(ValidationError, match="Rule"):
        DetectionResult(**valid_detection_data)


def test_detection_result_accepts_rule_at_maximum_length(valid_detection_data):
    rule = "a" * MAX_RULE_LENGTH
    valid_detection_data["rule"] = rule

    result = DetectionResult(**valid_detection_data)

    assert result.rule == rule


def test_detection_result_rejects_rule_over_maximum_length(valid_detection_data):
    valid_detection_data["rule"] = "a" * (MAX_RULE_LENGTH + 1)

    with pytest.raises(ValidationError, match="at most 64 characters"):
        DetectionResult(**valid_detection_data)


def test_detection_result_allows_omitted_description(valid_detection_data):
    valid_detection_data.pop("description")

    result = DetectionResult(**valid_detection_data)

    assert result.description is None


def test_detection_result_allows_description_at_maximum_length(
    valid_detection_data,
):
    description = "x" * MAX_DESCRIPTION_LENGTH
    valid_detection_data["description"] = description

    result = DetectionResult(**valid_detection_data)

    assert result.description == description


@pytest.mark.parametrize("description", ["", " ", "\t\n"])
def test_detection_result_rejects_blank_description(
    valid_detection_data, description
):
    valid_detection_data["description"] = description

    with pytest.raises(
        ValidationError,
        match="Description cannot be empty when provided",
    ):
        DetectionResult(**valid_detection_data)


def test_detection_result_strips_description(valid_detection_data):
    valid_detection_data["description"] = "  Suspicious request  "

    result = DetectionResult(**valid_detection_data)

    assert result.description == "Suspicious request"


def test_detection_result_rejects_description_over_maximum_length(
    valid_detection_data,
):
    valid_detection_data["description"] = "x" * (MAX_DESCRIPTION_LENGTH + 1)

    with pytest.raises(
        ValidationError,
        match="Description cannot exceed 512 characters",
    ):
        DetectionResult(**valid_detection_data)


def test_detection_result_rejects_unknown_fields(valid_detection_data):
    valid_detection_data["unexpected"] = True

    with pytest.raises(ValidationError, match="unexpected"):
        DetectionResult(**valid_detection_data)
