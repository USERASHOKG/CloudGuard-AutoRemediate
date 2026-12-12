# CloudGuard Architecture

CloudGuard separates detection, policy, execution, and audit concerns. A detector emits normalized findings. The policy engine maps each check to risk, action, and decision. The remediator executes only actions allowed by the current mode and writes an audit event for every outcome.

The default mode is dry-run. This makes the tool suitable for pull requests, scheduled assessments, and operator review. Production execution should use short-lived IAM roles, DynamoDB conditional writes for idempotency, CloudWatch metrics, and an approval workflow for changes with network or access blast radius.
