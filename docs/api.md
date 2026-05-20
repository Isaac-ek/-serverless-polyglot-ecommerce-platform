# API Documentation

Base URL:

```text
https://{api-id}.execute-api.{region}.amazonaws.com/{stage}
```

## Authentication

- Public routes:
  - `POST /users/register`
  - `GET /users/login-url`
  - `GET /products`
  - `GET /products/search`
- Protected routes require Cognito JWT:
  - `/users/profile`
  - `/basket`
  - `/orders`
- Admin route:
  - `POST /products`
  - `GET /admin/users/{user_id}`

## Headers

- `Authorization: Bearer <jwt>`
- `X-Correlation-Id: <uuid>` optional but recommended
- `X-Idempotency-Key: <stable-client-key>` required for safe order retries

## Endpoints

### Register user

`POST /users/register`

```json
{
  "email": "customer@example.com",
  "password": "ChangeMe!2026",
  "given_name": "Ada",
  "family_name": "Lovelace"
}
```

Response:

```json
{
  "userSub": "uuid",
  "userConfirmed": false,
  "message": "Registration submitted. Check email for confirmation link."
}
```

### Get login URL

`GET /users/login-url`

### Get profile

`GET /users/profile`

### Update profile

`PUT /users/profile`

```json
{
  "display_name": "Ada",
  "phone_number": "+15555550100",
  "marketing_opt_in": true
}
```

### Create product

`POST /products`

```json
{
  "sku": "SKU-1001",
  "name": "Serverless Mug",
  "description": "Ceramic mug for cloud engineers",
  "category": "merch",
  "price": 12.99,
  "currency": "USD",
  "inventory": 50
}
```

### List products

`GET /products?category=merch&limit=20&nextToken=<token>`

### Search products

`GET /products/search?q=serverless&limit=20&nextToken=<token>`

### Get basket

`GET /basket`

### Add basket item

`POST /basket/items`

```json
{
  "sku": "SKU-1001",
  "quantity": 2,
  "unitPrice": 12.99,
  "productName": "Serverless Mug"
}
```

### Update basket item

`PUT /basket/items/{sku}`

### Delete basket item

`DELETE /basket/items/{sku}`

### Create order

`POST /orders`

```json
{
  "paymentMethodToken": "tok_approved",
  "shippingAddress": {
    "line1": "1 Cloud Way",
    "city": "Lagos",
    "country": "NG"
  },
  "items": [
    {
      "sku": "SKU-1001",
      "quantity": 2,
      "unitPrice": 12.99,
      "productName": "Serverless Mug"
    }
  ]
}
```

Response:

```json
{
  "orderId": "uuid",
  "status": "PENDING"
}
```

