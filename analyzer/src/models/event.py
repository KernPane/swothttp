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
    body: str | None = None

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

