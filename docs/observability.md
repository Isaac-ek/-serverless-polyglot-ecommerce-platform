# Observability Strategy

## Logging

- Structured JSON logs in every Lambda
- Correlation IDs propagated from API Gateway into service handlers
- Minimal field set:
  - `level`
  - `message`
  - `service`
  - `correlationId`
  - service-specific identifiers like `orderId`

## Metrics and Alarms

Native metrics used first to avoid custom metric cost:

- Lambda `Errors`
- Lambda `Duration`
- SQS `ApproximateNumberOfMessagesVisible`
- SQS `ApproximateAgeOfOldestMessage`
- API Gateway `4XXError` and `5XXError`

Custom metric usage is intentionally constrained:

- One log metric filter for order consumer errors

Alarms configured:

- Order DLQ visible messages >= 1
- Order ingest Lambda errors >= 1 in 5 minutes

## Dashboard

CloudWatch dashboard includes:

- Lambda error widget
- Queue health widget

## Retention

- All Lambda log groups use 7-day retention
- This reduces storage charges and keeps noise low for a free-tier environment

## Failure Diagnosis Path

1. Check CloudWatch dashboard.
2. Inspect DLQ depth and oldest message age.
3. Review Step Functions execution history.
4. Search logs by correlation ID.
5. Re-drive failed DLQ messages after root cause fix.

