# CloudGuard Operations Runbook

## Review a scan

1. Run the scanner without `--apply-safe`.
2. Inspect `.runtime/remediation_plan.json`.
3. Confirm the finding, resource, risk, action, and reason.
4. Approve only low-risk actions according to the change policy.

## Handle an escalation

Review the resource state, identify the owner, and create a change ticket. Do not bypass the policy engine for security-group, IAM, region, or destructive actions.

## Audit and recovery

`audit.jsonl` is append-only in the local implementation. In AWS, write audit records to a protected DynamoDB table or S3 bucket with retention and access logging. Re-check resource state after a successful remediation before marking a finding resolved.
