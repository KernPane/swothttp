import re

from pydantic import BaseModel, ConfigDict, field_validator

from .event import Event


MAX_RULE_LENGTH = 64
MAX_DESCRIPTION_LENGTH = 512
VALID_SEVERITIES = frozenset({"low", "medium", "high", "critical"})


class DetectionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ip: str
    event: Event
    rule: str
    severity: str
    description: str | None = None
    
    @field_validator("rule")
    @classmethod
    def validate_rule(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Rule cannot be empty")
        rule_pattern = rf"[a-z][a-z0-9_]{{0,{MAX_RULE_LENGTH - 1}}}"
        if re.fullmatch(rule_pattern, value) is None:
            raise ValueError(
                "Rule must be lowercase snake_case with at most "
                f"{MAX_RULE_LENGTH} characters"
            )
        return value

    @field_validator("severity")
    @classmethod
    def validate_severity(cls, value: str) -> str:
        value = value.strip().lower()
        if value not in VALID_SEVERITIES:
            choices = ", ".join(sorted(VALID_SEVERITIES))
            raise ValueError(f"Severity must be one of: {choices}")
        return value

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip()
        if not value:
            raise ValueError("Description cannot be empty when provided")
        if len(value) > MAX_DESCRIPTION_LENGTH:
            raise ValueError(
                "Description cannot exceed "
                f"{MAX_DESCRIPTION_LENGTH} characters"
            )
        return value
