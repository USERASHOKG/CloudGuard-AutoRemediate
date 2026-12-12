from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any
import json


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class Finding:
    finding_id: str
    resource_type: str
    resource_id: str
    check: str
    region: str
    details: dict[str, Any]

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Finding":
        return cls(value["finding_id"], value["resource_type"], value["resource_id"], value["check"], value.get("region", "unknown"), value.get("details", {}))


@dataclass
class RemediationPlan:
    finding_id: str
    risk: str
    action: str
    decision: str
    reason: str
    status: str = "PLANNED"
    remediation_key: str = ""

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.as_dict(), sort_keys=True)
