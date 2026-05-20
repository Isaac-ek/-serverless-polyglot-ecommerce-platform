# FinOps Optimization Summary

## What is optimized

- Compute cost through arm64 Lambda and short execution windows
- Storage cost through small DynamoDB items and TTL cleanup
- Integration cost through batched SQS polling and compact Step Functions
- Operations cost through limited dashboards, metric filters, and retention periods

## Guardrails

- API Gateway throttle and quota
- Log retention at 7 days
- No always-on infrastructure
- No NAT Gateway
- No relational database baseline cost

## Recommendations

- Add an AWS Budget alert at $5 and $10
- Use separate stacks only for `dev` and `prod` if budget is tight
- Turn off production-like synthetic traffic in lower environments

