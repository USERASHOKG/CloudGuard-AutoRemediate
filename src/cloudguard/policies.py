from .models import Finding, RemediationPlan

POLICIES = {
    "S3_PUBLIC": ("HIGH", "RESTRICT_PUBLIC_ACCESS", "APPROVAL_REQUIRED"),
    "S3_UNENCRYPTED": ("MEDIUM", "ENABLE_DEFAULT_ENCRYPTION", "APPROVAL_REQUIRED"),
    "OPEN_SECURITY_GROUP": ("HIGH", "RESTRICT_INGRESS", "APPROVAL_REQUIRED"),
    "STALE_IAM_KEY": ("MEDIUM", "DISABLE_STALE_KEY", "APPROVAL_REQUIRED"),
    "MISSING_EC2_TAG": ("LOW", "ADD_REQUIRED_TAGS", "AUTO_REMEDIATE"),
    "WRONG_REGION": ("CRITICAL", "MANUAL_REVIEW", "ESCALATE"),
}


def plan(finding: Finding) -> RemediationPlan:
    risk, action, decision = POLICIES.get(finding.check, ("CRITICAL", "MANUAL_REVIEW", "ESCALATE"))
    reason = {
        "AUTO_REMEDIATE": "Low-blast-radius metadata change is safe to automate.",
        "APPROVAL_REQUIRED": "Infrastructure or access change requires human approval.",
        "ESCALATE": "Unknown or high-blast-radius action must be reviewed manually.",
    }[decision]
    return RemediationPlan(finding.finding_id, risk, action, decision, reason, remediation_key=f"{finding.finding_id}:{action}")
