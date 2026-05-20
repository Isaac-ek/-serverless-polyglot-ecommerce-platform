# Architecture Overview

## Goals

This platform demonstrates enterprise serverless patterns while staying practical for the AWS Free Tier in 2026:

- Event-driven microservices
- CQRS-oriented separation of write and read flows
- Saga orchestration with compensation
- Zero-trust security defaults
- Cost-aware operational controls
- Polyglot runtime strategy based on workload shape

## Service Responsibilities

### User Service

- Runtime: Python 3.12 Lambda with FastAPI and Mangum
- Responsibilities:
  - User registration
  - Cognito Hosted UI login URL generation
  - Profile read/update
  - RBAC-aware admin lookup
- Trigger integrations:
  - API Gateway
  - Cognito PostConfirmation Lambda trigger

### Product Catalogue Service

- Runtime: Go on Lambda arm64
- Responsibilities:
  - Product create for admins
  - Product list
  - Category filter
  - Prefix search
  - Cursor pagination
- Rationale:
  - Fast cold starts
  - Good fit for read-heavy handlers

### Basket Service

- Runtime: Node.js 20 Lambda arm64
- Responsibilities:
  - Get basket
  - Add/update/remove items
  - TTL-managed basket expiration
- Rationale:
  - Lightweight JSON manipulation
  - Simple mutable document flow

### Order Service

- Runtime: Python 3.12 Lambda
- Responsibilities:
  - Accept order commands
  - Publish order domain events
  - Consume order events from SQS
  - Start saga orchestration
  - Execute saga tasks
  - Send notifications
  - Process SES bounce/complaint feedback

## Request and Event Flow

### Synchronous command/query flow

1. Client authenticates through Cognito.
2. API Gateway validates JWTs for protected routes.
3. Lambda handlers execute least-privilege operations against DynamoDB.

### Asynchronous order flow

1. `POST /orders` stores the pending order and idempotency record.
2. Order Service publishes `OrderCreated` to a custom EventBridge bus.
3. EventBridge rule forwards the event to SQS.
4. SQS consumer starts the Step Functions saga.
5. Saga performs validation, inventory reservation, payment, confirmation, and notification.
6. On failure, saga releases inventory and marks the order as compensated.

## CQRS Pattern

Write models:

- User registration/profile mutations
- Basket mutations
- Product creation
- Order command ingestion

Read models:

- User profile lookup
- Product catalogue list/search/category queries
- Basket fetch

The platform intentionally keeps the read model in the same DynamoDB table to stay within the free tier while still separating command and query logic at the service layer.

## Distributed Transaction Strategy

The order workflow uses saga orchestration instead of a multi-service ACID transaction:

- Forward path:
  - Validate order
  - Reserve inventory
  - Process payment
  - Confirm order
  - Notify customer
- Compensation path:
  - Release inventory
  - Mark order as cancelled due to payment failure
  - Emit rollback event details

## Free Tier Design Decisions

- No VPC attachment for Lambdas, which avoids NAT Gateway cost.
- DynamoDB `PAY_PER_REQUEST` avoids idle capacity waste.
- Step Functions keeps only a small number of states and retries.
- SQS long polling reduces empty receives.
- CloudWatch log retention is set to 7 days.
- API throttles help prevent accidental request bursts.

