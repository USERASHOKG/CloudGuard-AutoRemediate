from .audit import AuditLog
from .models import Finding, RemediationPlan


class Remediator:
    def __init__(self, audit: AuditLog, apply_safe: bool = False):
        self.audit = audit
        self.apply_safe = apply_safe
        self.completed: set[str] = set()

    def execute(self, finding: Finding, plan: RemediationPlan) -> RemediationPlan:
        if plan.remediation_key in self.completed:
            plan.status = "SKIPPED_DUPLICATE"
        elif plan.decision == "AUTO_REMEDIATE" and self.apply_safe:
            plan.status = "APPLIED_SIMULATION"
            self.completed.add(plan.remediation_key)
        elif plan.decision == "AUTO_REMEDIATE":
            plan.status = "DRY_RUN"
        elif plan.decision == "APPROVAL_REQUIRED":
            plan.status = "PENDING_APPROVAL"
        else:
            plan.status = "ESCALATED"
        self.audit.write({"finding_id": finding.finding_id, "resource_id": finding.resource_id, "action": plan.action, "decision": plan.decision, "status": plan.status, "risk": plan.risk})
        return plan
