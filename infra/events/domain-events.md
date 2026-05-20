# Domain Events

## Event Bus

- Custom EventBridge bus:
  - `${ProjectName}-${EnvironmentName}-bus`

## Published Events

### UserRegistered

- Source: `commerce.users`
- Producer: Cognito PostConfirmation Lambda
- Consumer options:
  - analytics
  - CRM
  - onboarding workflows

### OrderCreated

- Source: `commerce.orders`
- Producer: Order API Lambda
- Routed to SQS for durable decoupling before saga start

### InventoryReserved

- Source: `commerce.inventory`
- Producer: inventory reservation saga task

### PaymentFailed

- Source: `commerce.payments` or `commerce.orders`
- Producer: payment task or compensation flow

### OrderCompleted

- Source: `commerce.orders`
- Producer: confirm-order saga task

## Reliability Controls

- SQS decoupling between EventBridge and order orchestration
- DLQ after 3 receives
- Idempotency record for order commands
- Processed-event registry for duplicate event suppression
- Minimal retries in saga to avoid runaway transition cost

