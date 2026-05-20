# DynamoDB Schema

## Table Strategy

Single-table design with `PK` and `SK` plus two GSIs:

- Base table: transactional writes and entity lookups
- `GSI1`: category and user-based access patterns
- `GSI2`: product search prefix access pattern

Billing mode is `PAY_PER_REQUEST`.

## Access Patterns

### User Service

- Fetch profile by user id
  - `PK = USER#<sub>`
  - `SK = PROFILE`
- Admin lookup by direct key
  - same as above

### Product Service

- Create/read product
  - `PK = PRODUCT`
  - `SK = SKU#<sku>`
- List products
  - query `PK = PRODUCT`
- Filter by category
  - `GSI1PK = CATEGORY#<CATEGORY>`
  - sorted by `GSI1SK = NAME#<normalized-name>#SKU#<sku>`
- Prefix search
  - `GSI2PK = SEARCH`
  - `begins_with(GSI2SK, <normalized-search-prefix>)`

### Basket Service

- Get basket by user
  - `PK = USER#<sub>`
  - `SK = BASKET`
- TTL expiry
  - `expiresAt`

### Order Service

- Get order by id
  - `PK = ORDER#<orderId>`
  - `SK = ORDER`
- List user orders
  - `GSI1PK = USER#<sub>`
  - `GSI1SK = ORDER#<epoch>#<orderId>`
- Idempotency key
  - `PK = IDEMPOTENCY#<sub>#<key>`
  - `SK = ORDER`
- Processed event registry
  - `PK = EVENT#<eventId>`
  - `SK = PROCESSED`

### SES suppression list

- `PK = EMAIL#<email>`
- `SK = SUPPRESSION`

## Example Records

### Product

```json
{
  "PK": "PRODUCT",
  "SK": "SKU#SKU-1001",
  "entityType": "Product",
  "sku": "SKU-1001",
  "name": "Serverless Mug",
  "nameNormalized": "serverless mug",
  "category": "merch",
  "price": 12.99,
  "currency": "USD",
  "inventory": 50,
  "version": 1,
  "GSI1PK": "CATEGORY#MERCH",
  "GSI1SK": "NAME#serverless mug#SKU#SKU-1001",
  "GSI2PK": "SEARCH",
  "GSI2SK": "serverless mug#SKU#SKU-1001"
}
```

### User profile

```json
{
  "PK": "USER#0f1d8f13-3c17-4d2e-91ee-2da1f3d7b9de",
  "SK": "PROFILE",
  "entityType": "UserProfile",
  "email": "customer@example.com",
  "displayName": "Ada",
  "version": 1
}
```

### Basket

```json
{
  "PK": "USER#0f1d8f13-3c17-4d2e-91ee-2da1f3d7b9de",
  "SK": "BASKET",
  "entityType": "Basket",
  "items": [
    {
      "sku": "SKU-1001",
      "quantity": 2,
      "unitPrice": 12.99,
      "productName": "Serverless Mug"
    }
  ],
  "version": 3,
  "expiresAt": 1760000000
}
```

### Order

```json
{
  "PK": "ORDER#c752b6a0-11ab-4ae9-8c65-dfe7d1a58f0b",
  "SK": "ORDER",
  "entityType": "Order",
  "orderId": "c752b6a0-11ab-4ae9-8c65-dfe7d1a58f0b",
  "userId": "0f1d8f13-3c17-4d2e-91ee-2da1f3d7b9de",
  "status": "PENDING",
  "totalAmount": 25.98,
  "version": 1,
  "GSI1PK": "USER#0f1d8f13-3c17-4d2e-91ee-2da1f3d7b9de",
  "GSI1SK": "ORDER#1760000000#c752b6a0-11ab-4ae9-8c65-dfe7d1a58f0b"
}
```

## Conditional Writes and Optimistic Locking

- User profile updates use `version` checks.
- Basket updates use `version` checks.
- Product creation uses `attribute_not_exists`.
- Order create uses `attribute_not_exists`.
- Idempotency and processed-event records use conditional writes to prevent duplicates.

## Query Optimization Notes

- Product category filtering avoids scans by routing to `GSI1`.
- Prefix search uses normalized names on `GSI2`.
- Orders by user are time-sortable because the epoch sits in `GSI1SK`.
- TTL cleanup is used only where natural expiration exists, such as baskets and short-lived dedupe records.

