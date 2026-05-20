# Example Payloads

## Domain Events

### OrderCreated

```json
{
  "eventId": "de4a3e8e-4c5f-4f90-914e-b21975cfbe97",
  "orderId": "c752b6a0-11ab-4ae9-8c65-dfe7d1a58f0b",
  "userId": "0f1d8f13-3c17-4d2e-91ee-2da1f3d7b9de",
  "correlationId": "5b85c4f7-dc9a-4c92-a718-6a8c2322535a",
  "occurredAt": 1760000000
}
```

### InventoryReserved

```json
{
  "orderId": "c752b6a0-11ab-4ae9-8c65-dfe7d1a58f0b",
  "eventId": "reserve-c752b6a0-11ab-4ae9-8c65-dfe7d1a58f0b",
  "occurredAt": 1760000002
}
```

### PaymentFailed

```json
{
  "orderId": "c752b6a0-11ab-4ae9-8c65-dfe7d1a58f0b",
  "eventId": "payment-failed-c752b6a0-11ab-4ae9-8c65-dfe7d1a58f0b",
  "reason": "payment_declined",
  "occurredAt": 1760000004
}
```

### OrderCompleted

```json
{
  "orderId": "c752b6a0-11ab-4ae9-8c65-dfe7d1a58f0b",
  "eventId": "complete-c752b6a0-11ab-4ae9-8c65-dfe7d1a58f0b",
  "occurredAt": 1760000005
}
```

### UserRegistered

```json
{
  "userId": "0f1d8f13-3c17-4d2e-91ee-2da1f3d7b9de",
  "email": "customer@example.com",
  "occurredAt": 1760000000
}
```

