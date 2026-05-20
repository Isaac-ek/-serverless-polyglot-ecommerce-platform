# Rollback Procedures

## Strategy

The platform uses immutable Lambda versions produced by SAM deployments and CloudFormation-managed infrastructure.

## Application Rollback

1. Identify the last known good git tag or commit.
2. Re-run `sam deploy` from that revision.
3. Verify health by calling `/healthz`, `/products`, and a representative authenticated route.
4. If a function-level rollback is needed immediately, move the Lambda alias to the previous version, then reconcile with infrastructure in source control.

## Infrastructure Rollback

1. Review CloudFormation stack events for the failed deployment.
2. If the stack is in `UPDATE_ROLLBACK_FAILED`, use `continue-update-rollback`.
3. Re-deploy the prior known good template.

## Message Recovery

If the order consumer or saga logic fails:

1. Inspect the DLQ payloads.
2. Fix the issue.
3. Re-drive or replay the messages.
4. Check the processed-event registry pattern if the same event id needs to be replayed with care.

## Data Recovery

- Orders are append-friendly and versioned.
- Inventory corrections can be replayed by inspecting order status versus product inventory.
- For dev/test environments, restore from exported table backups if you enable them later.

