import json
from pathlib import Path
from .audit import AuditLog
from .models import Finding
from .policies import plan
from .remediator import Remediator


def scan(path: Path, workdir: Path, apply_safe: bool = False) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    findings = [Finding.from_dict(item) for item in payload]
    remediator = Remediator(AuditLog(workdir / "audit.jsonl"), apply_safe=apply_safe)
    results = []
    for finding in findings:
        result = remediator.execute(finding, plan(finding))
        results.append(result.as_dict())
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "remediation_plan.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results
