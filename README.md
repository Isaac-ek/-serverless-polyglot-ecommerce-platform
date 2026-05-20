# Serverless Polyglot E-Commerce Platform on AWS

This repository implements a production-oriented, free-tier-aware, serverless e-commerce backend on AWS using API Gateway, Lambda, DynamoDB, EventBridge, SQS, Step Functions, Cognito, SES, CloudWatch, SSM Parameter Store, IAM least privilege, GitHub Actions, and AWS SAM.

The design intentionally favors:

- Event-driven microservices with asynchronous boundaries where they matter most.
- CQRS-style separation between write flows and read models.
- Low-cost defaults that stay inside the AWS Free Tier envelope for low-volume environments.
- Zero-trust controls, explicit IAM policies, and no hardcoded application secrets.
- Operational simplicity so the stack can be deployed immediately with `sam build` and `sam deploy`.

## Services

- User Service: Python FastAPI Lambda with Cognito registration/profile flows, JWT claim validation, and RBAC.
- Product Catalogue Service: Go Lambda optimized for low cold start latency and DynamoDB query patterns.
- Basket Service: Node.js Lambda with TTL-based cart expiration and optimistic locking.
- Order Service: Python event-driven workflow using EventBridge, SQS, and Step Functions Saga orchestration.

## Architecture

High-level flow:

1. Clients authenticate with Cognito Hosted UI or the registration endpoint.
2. API Gateway applies Cognito JWT authorization and throttling.
3. Product and basket queries hit DynamoDB directly through Lambda read models.
4. Order creation writes a pending order and publishes `OrderCreated` to EventBridge.
5. EventBridge routes the order event to SQS.
6. The SQS consumer starts the Step Functions Saga.
7. Saga tasks validate the order, reserve inventory, process payment, confirm the order, and notify the customer.
8. Failures trigger compensation that releases inventory and emits rollback events.

## Repository Layout

```text
.
├── .github/workflows/          # CI/CD pipelines
├── diagrams/                   # Mermaid architecture, data model, event, and saga diagrams
├── docs/                       # Runbooks, API docs, schema docs, security, observability, cost analysis
├── postman/                    # Postman collection
├── scripts/                    # Deploy, rollback, and seed scripts
├── services/
│   ├── user-service/           # Python FastAPI Lambda + Cognito post-confirmation trigger
│   ├── product-service/        # Go Lambda for product catalogue reads/writes
│   ├── basket-service/         # Node.js Lambda for basket CRUD
│   └── order-service/          # Python Lambda handlers for order ingest, consumer, saga tasks, SES feedback
├── template.yaml               # Deployable AWS SAM template
└── Makefile                    # Validation, build, and test helpers
```

## Quick Start

### Prerequisites

- AWS SAM CLI
- AWS CLI v2
- Python 3.12
- Go 1.22+
- Node.js 20+
- A verified SES sender identity

### Deploy

```bash
chmod +x scripts/deploy.sh scripts/rollback.sh scripts/seed-sample-data.sh
./scripts/deploy.sh
```

Optional parameter overrides can be passed with `sam deploy` or through environment variables consumed by the script.

Common first-deploy overrides:

```bash
sam deploy \
  --parameter-overrides \
    ProjectName=ecommerce-platform \
    EnvironmentName=dev \
    VerifiedEmailSender=noreply@example.com \
    AllowedOrigin=https://your-frontend.example.com \
    CognitoCallbackUrl=https://your-frontend.example.com/callback \
    CognitoLogoutUrl=https://your-frontend.example.com/logout
```

### Test

```bash
make test
make validate
```

For the exact local validation flow that worked during setup, see [Local Validation](docs/local-validation.md).

## Free Tier Positioning

This implementation stays cost-conscious by default:

- Lambda uses arm64, short timeouts, and no VPC or NAT Gateway.
- DynamoDB uses `PAY_PER_REQUEST`.
- SQS uses long polling and small workload assumptions.
- Step Functions uses a compact five-step saga.
- Log retention is capped at 7 days.
- CloudWatch custom metrics are limited to a single error metric filter.
- API Gateway throttling and usage plans protect against accidental cost spikes.

## Key Operational Docs

- [Architecture](docs/architecture.md)
- [DynamoDB Schema](docs/dynamodb-schema.md)
- [API Documentation](docs/api.md)
- [Observability](docs/observability.md)
- [Security](docs/security.md)
- [Cost Analysis](docs/cost-analysis.md)
- [Rollback Procedures](docs/rollback.md)
- [Local Validation](docs/local-validation.md)
- [Troubleshooting](docs/troubleshooting.md)

GitHub workflow helpers:

- [Pull Request Template](.github/pull_request_template.md)
- [CODEOWNERS](.github/CODEOWNERS) and replace the placeholder team with your actual GitHub org/team
