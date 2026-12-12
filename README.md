# CloudGuard AutoRemediate

**AWS Security, Compliance, and L1 Remediation Platform**  
Built by **Ashok G.**

CloudGuard AutoRemediate scans AWS-style resource findings, classifies risk, generates safe remediation plans, and records an auditable result. It is designed to automate low-risk L1 cloud operations while requiring approval or manual escalation for destructive or ambiguous actions.

## Architecture

```text
AWS Config / CloudTrail / scheduled scan
                    |
                    v
             Finding normalizer
                    |
                    v
             Policy engine
        /          |           \
   SAFE FIX   APPROVAL       ESCALATE
      |           |              |
      v           v              v
  Lambda/IaC   human gate     incident log
                    |
                    v
              Audit records
```

The local engine uses JSON fixtures and does not modify an AWS account. In production, the scanner can consume AWS Config or boto3 results, Lambda can execute approved safe actions, CloudWatch can alert on unresolved findings, and Terraform can provision the platform boundary.

## Checks demonstrated

- Public S3 bucket
- S3 bucket without encryption
- Overly permissive security group
- IAM access key older than the policy threshold
- EC2 instance missing required tags
- Resource outside the approved region

## Risk model

| Risk | Example | Default action |
|---|---|---|
| Low | Add a missing EC2 tag | Auto-remediate in dry-run mode |
| Medium | Enable S3 default encryption | Approval or controlled auto-remediation |
| High | Restrict a public security group | Approval required |
| Critical | Delete or disable a resource | Manual escalation only |

## Run locally

```bash
git clone https://github.com/USERASHOKG/CloudGuard-AutoRemediate.git
cd CloudGuard-AutoRemediate
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

pip install -e ".[dev]"
pytest -q
```

Run a dry-run scan:

```bash
python -m cloudguard.cli scan sample_findings/findings.json --workdir .runtime
```

Apply only findings explicitly marked as safe:

```bash
python -m cloudguard.cli scan sample_findings/findings.json --workdir .runtime --apply-safe
```

Generated files:

```text
.runtime/remediation_plan.json   Planned and executed actions
.runtime/audit.jsonl             Append-only audit records
```

## Design decisions

- **Dry-run by default:** a scan never changes infrastructure unless `--apply-safe` is explicitly provided.
- **Idempotent actions:** remediation keys are derived from finding ID and action, preventing duplicate execution.
- **Risk boundaries:** security-group restriction and destructive actions are never automatically applied.
- **Auditability:** every decision records finding, risk, action, status, and reason.
- **Least privilege:** production Lambda roles should grant only the specific read and remediation permissions required.

## Interview questions

### Why use dry-run mode?
To make the tool safe for assessment and CI. Operators can review the plan before any account mutation.

### How do you prevent remediation loops?
Use a deterministic remediation key, persist execution state, and re-check the resource after remediation. A successful action should not be scheduled again for the same resource state.

### How would you deploy this on AWS?
Use EventBridge or a scheduled Lambda for scanning, S3/DynamoDB for state, CloudWatch for alarms, SNS or an incident system for notification, and Terraform for repeatable infrastructure.

### How do you decide what can be automated?
Classify actions by blast radius. Tagging and evidence collection are low risk; changing network access is higher risk; deletion is never automatic by default.

### What would you improve for production?
Add boto3 integrations, DynamoDB conditional state writes, AWS Config aggregation, approval workflows, KMS encryption, IAM policy validation, integration tests, and metrics for remediation success and escalation backlog.

## Useful files

- `src/cloudguard/scanner.py` — finding normalization and scan flow
- `src/cloudguard/policies.py` — risk and remediation policy
- `src/cloudguard/remediator.py` — idempotent dry-run/apply engine
- `src/cloudguard/audit.py` — audit record persistence
- `terraform/` — AWS infrastructure starting point
- `lambda/handler.py` — event entry point
