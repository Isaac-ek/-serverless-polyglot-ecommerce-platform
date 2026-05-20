# Cost Analysis and Free Tier Guardrails

## Assumptions

Low-volume dev or demo environment:

- 25,000 API calls/month
- 20,000 Lambda invocations/month
- 1,000 orders/month
- 1,000 Step Functions executions/month
- 1,000 SES emails/month
- Single AWS Region

## Free Tier Fit

### Lambda

- AWS Free Tier includes 1M requests/month and 400,000 GB-seconds/month
- This solution is well below that threshold under the assumed workload

### DynamoDB

- On-demand pricing means zero idle capacity cost
- The design keeps item sizes small and write patterns efficient
- Free-tier treatment varies over time, so the safest approach is to keep usage very low and monitor billing

### API Gateway

- HTTP traffic should remain low-volume
- REST API is used because it was explicitly required, even though HTTP API could be cheaper

### Step Functions

- Saga is limited to a compact path of 5 forward states plus 2 compensation states
- 1,000 successful orders/month at 5 states each is about 5,000 transitions/month
- To stay under the user’s target of 4,000 transitions/month, keep successful order volume below about 800/month in a single environment or reduce usage in non-prod environments

### SQS and EventBridge

- Low event volume makes both negligible for a free-tier-minded demo environment

### CloudWatch

- 7-day retention keeps log storage minimal
- Custom metrics are minimized

## Estimated Monthly Spend

Estimated low-volume dev environment:

- Lambda: $0.00 under free tier
- DynamoDB: very low, often near $0 at small scale
- SQS/EventBridge: near $0 at demo scale
- Step Functions: low single-digit USD if order volume grows beyond the target envelope
- CloudWatch Logs: low, but can become the first noticeable cost if logs are verbose
- SES: often very low, subject to current AWS pricing and verification model

## FinOps Controls Implemented

- Pay-per-request DynamoDB
- No NAT Gateway
- No VPC endpoints
- Short Lambda timeouts
- Arm64 Lambda
- 7-day log retention
- Usage plan throttling
- Minimal custom metrics
- Event batching on SQS
- Free-tier-friendly default stage counts

## Governance Recommendations

- Use AWS Budgets with a monthly alarm at $5
- Tag all resources by application and environment
- Keep only `dev` active unless `prod` is truly needed
- Tear down preview stacks after testing

