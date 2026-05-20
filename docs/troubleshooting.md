# Troubleshooting Guide

## `sam build` fails for Go

- Confirm Go 1.22+ is installed.
- Run `go mod tidy` inside [services/product-service](/Users/user/Documents/AWS/services/product-service).
- Re-run `sam build`.

## Cognito login fails

- Verify the callback URL in the user pool client.
- Confirm the hosted UI domain is unique in the account and region.
- If using Google social login, confirm both SSM parameter paths exist.

## SES emails are not delivered

- Confirm the sender identity is verified.
- Check whether the account is still in SES sandbox mode.
- Inspect bounce and complaint entries stored under `EMAIL#<address>` suppression items.

## Order stuck in pending

- Check EventBridge rule delivery to SQS.
- Check SQS queue depth and DLQ depth.
- Inspect Step Functions execution history for the matching `orderId`.

## Duplicate order attempts

- Verify the client is sending a stable `X-Idempotency-Key`.
- Confirm the idempotency record exists in DynamoDB.

## Basket updates conflict

- Concurrent basket writes can fail optimistic locking in high-contention scenarios.
- Retry client-side after refreshing the latest basket state.

