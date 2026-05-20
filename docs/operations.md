# Operations Runbook

## Daily Checks

1. Review the CloudWatch dashboard for Lambda errors and queue depth.
2. Confirm the DLQ remains empty.
3. Review recent Step Functions failures.
4. Check SES suppression entries if customer email issues are reported.

## Incident Response Priorities

### Priority 1: Order flow broken

1. Check `/products` and `/users/login-url` as quick availability probes.
2. Inspect the order queue and DLQ.
3. Inspect the latest Step Functions execution for the affected `orderId`.
4. If needed, pause new traffic by tightening API usage or temporarily restricting client access.

### Priority 2: Authentication failures

1. Check Cognito hosted UI domain health and callback URLs.
2. Confirm JWT claims are present in API Gateway requests.
3. Review recent user-service logs for authorization failures.

### Priority 3: Email delivery degradation

1. Confirm SES sender verification status.
2. Inspect SNS feedback processing logs.
3. Look up `EMAIL#<recipient>` suppression records in DynamoDB.

## DLQ Redrive Guidance

1. Fix the underlying bug first.
2. Inspect a sample failed message from the DLQ.
3. Confirm the message `eventId` is safe to replay.
4. Re-drive the message to the source queue in controlled batches.

