import http
from datetime import datetime
from ipaddress import ip_address

from pydantic import BaseModel, ConfigDict, StrictInt, field_validator

class Event(BaseModel):
    model_config = ConfigDict(extra="forbid")

    timestamp: datetime
    ip: str
    port: StrictInt
    method: str
    path: str
    user_agent: str | None = None

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Timestamp must be timezone-aware")
        return value

    @field_validator("ip")
    @classmethod
    def validate_ip(cls, value: str) -> str:
        try:
            ip_address(value)
        except ValueError as exc:
            raise ValueError("Invalid IP address") from exc
        return value

    @field_validator("port")
    @classmethod
    def validate_port(cls, value: int) -> int:
        if not 1 <= value <= 65535:
            raise ValueError("Port must be between 1 and 65535")
        return value

    @field_validator("method")
    @classmethod
    def validate_method(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Method cannot be empty")

        try:
            http.HTTPMethod(value)
        except ValueError as exc:
            raise ValueError("Invalid HTTP method") from exc
        return value

    @field_validator("path")
    @classmethod
    def validate_path(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Path cannot be empty")
        return value

    @field_validator("user_agent")
    @classmethod
    def validate_user_agent(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not value.strip():
            raise ValueError("User-Agent cannot be empty")
        return value
