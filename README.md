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

## Design FAQ

This section explains the design in plain language. The local repository uses JSON findings and simulation, so it can be reviewed without changing a real AWS account.

### Why is dry-run the default?

Security and infrastructure changes can have a large blast radius. Dry-run mode produces a plan and an audit record without modifying an account. An operator can review the finding, risk, action, and reason before a controlled execution path is enabled.

### How does the tool decide what it may automate?

The policy engine maps each finding type to a risk level and decision. Adding a missing tag is low risk and can be simulated as an automatic action. Changing network access or disabling a key requires approval. Unknown, region, or destructive actions are escalated instead of being applied automatically.

### How are remediation loops avoided?

Every plan has a deterministic key made from the finding ID and action. The remediator tracks completed keys so the same action is not executed twice in one run. In production, that state would be stored with a conditional write in DynamoDB, and the resource would be rechecked after remediation.

### What happens to risky findings?

They become `PENDING_APPROVAL` or `ESCALATED`, depending on the policy. This makes the boundary visible rather than silently ignoring the finding. A production workflow could connect those states to a change-management or incident system.

### How would the AWS version be connected?

AWS Config, CloudTrail, or a scheduled assessment could provide findings. EventBridge or Lambda could start the scan, DynamoDB could store state, CloudWatch could alert on unresolved findings, and SNS or an incident platform could notify owners. Terraform would keep the platform configuration repeatable.

### What would be added before production use?

The next steps would be boto3-backed detectors, AWS Config aggregation, DynamoDB conditional state writes, an approval workflow, KMS encryption, least-privilege IAM policies, post-action verification, integration tests, and metrics for remediation success and escalation backlog.

## Useful files

- `src/cloudguard/scanner.py` — finding normalization and scan flow
- `src/cloudguard/policies.py` — risk and remediation policy
- `src/cloudguard/remediator.py` — idempotent dry-run/apply engine
- `src/cloudguard/audit.py` — audit record persistence
- `terraform/` — AWS infrastructure starting point
- `lambda/handler.py` — event entry point
