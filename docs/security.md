# Security Strategy

## Zero-Trust Principles Applied

- Every protected API call requires a valid Cognito JWT.
- Admin-only actions are group-gated.
- Each Lambda has least-privilege IAM scoped to only the resources and actions it needs.
- No service trusts client-supplied state without validation.

## Identity and Access

- Cognito User Pool for customer identities
- Group-based authorization for `customer` and `admin`
- Hosted UI enabled for standards-based login without custom auth servers
- Social login support is optional and parameterized through SSM-backed Google IdP secrets

## Secrets and Configuration

- No hardcoded secrets in source
- Shared config is passed as environment variables from SAM
- Durable configuration references are stored in SSM Parameter Store
- SES sender, user pool ids, and event bus name are published to SSM

## Encryption

- DynamoDB server-side encryption enabled
- SQS queues encrypted with AWS-managed KMS keys
- Lambda environment values are encrypted by AWS-managed keys
- HTTPS termination is enforced at API Gateway

## Input Validation

- API Gateway request models validate common payload structure
- FastAPI and service-layer validation enforce deeper checks
- DynamoDB conditional writes protect against stale or conflicting updates

## Network and VPC Considerations

- Lambdas are intentionally not placed in a VPC
- This avoids NAT Gateway cost and reduces cold start latency
- Because only managed AWS services are used, a VPC is not required

## DevSecOps Controls

- CI runs linting and tests
- Static dependency vulnerability scanning via Trivy
- `sam validate --lint` catches infrastructure issues early
- OIDC avoids long-lived AWS deployment credentials in GitHub

