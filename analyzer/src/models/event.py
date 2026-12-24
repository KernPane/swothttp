from datetime import datetime
from ipaddress import ip_address
from pydantic import BaseModel, ConfigDict, field_validator

class Event(BaseModel):
    model_config = ConfigDict(extra="forbid")

    timestamp: datetime
    ip: str
    port: int
    method: str
    path: str
    user_agent: str | None = None

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value: datetime) -> datetime:
        return value

    @field_validator("ip")
    @classmethod
    def validate_ip(cls, value: str) -> str:
        ip_address(value)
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
        if not value:
            raise ValueError("Method cannot be empty")
        return value

    @field_validator("path")
    @classmethod
    def validate_path(cls, value: str) -> str:
        if not value:
            raise ValueError("Path cannot be empty")
        return value

    @field_validator("user_agent")
    @classmethod
    def validate_user_agent(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not value:
            raise ValueError("User-Agent cannot be empty")
        return value