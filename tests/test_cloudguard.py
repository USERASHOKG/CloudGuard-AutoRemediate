import json
from pathlib import Path
from cloudguard.audit import AuditLog
from cloudguard.models import Finding
from cloudguard.policies import plan
from cloudguard.remediator import Remediator
from cloudguard.scanner import scan

ROOT = Path(__file__).parents[1]


def test_policy_separates_safe_and_risky_actions():
    safe = plan(Finding.from_dict({"finding_id":"1","resource_type":"ec2","resource_id":"i-1","check":"MISSING_EC2_TAG"}))
    risky = plan(Finding.from_dict({"finding_id":"2","resource_type":"sg","resource_id":"sg-1","check":"OPEN_SECURITY_GROUP"}))
    assert safe.decision == "AUTO_REMEDIATE"
    assert risky.decision == "APPROVAL_REQUIRED"


def test_default_scan_is_dry_run(tmp_path):
    results = scan(ROOT / "sample_findings/findings.json", tmp_path)
    statuses = {item["status"] for item in results}
    assert "DRY_RUN" in statuses
    assert "PENDING_APPROVAL" in statuses
    assert "ESCALATED" in statuses
    assert (tmp_path / "audit.jsonl").exists()


def test_safe_action_can_be_applied_and_is_idempotent(tmp_path):
    finding = Finding.from_dict({"finding_id":"1","resource_type":"ec2","resource_id":"i-1","check":"MISSING_EC2_TAG"})
    remediator = Remediator(AuditLog(tmp_path / "audit.jsonl"), apply_safe=True)
    remediation = plan(finding)
    assert remediator.execute(finding, remediation).status == "APPLIED_SIMULATION"
    assert remediator.execute(finding, remediation).status == "SKIPPED_DUPLICATE"
    assert len((tmp_path / "audit.jsonl").read_text().splitlines()) == 2
