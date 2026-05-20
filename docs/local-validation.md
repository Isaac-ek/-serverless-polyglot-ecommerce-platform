# Local Validation Guide

## Tooling

- Python 3.11 or 3.12
- Node.js 20
- Go 1.22+
- AWS SAM CLI

## Commands

### Python

```bash
python3.11 -m venv .venv311
.venv311/bin/pip install -r services/user-service/requirements.txt -r services/order-service/requirements.txt
PYTHONPATH=services/user-service .venv311/bin/pytest -q services/user-service/tests
PYTHONPATH=services/order-service .venv311/bin/pytest -q services/order-service/tests
```

### Node

```bash
cd services/basket-service
npm install
npm test
```

### Go

```bash
cd services/product-service
go mod tidy
go test ./...
```

### SAM

```bash
sam validate --lint --template-file template.yaml
sam build --template-file template.yaml
sam local start-api
```

Notes:

- Python 3.14 is not recommended for this repo right now because `pydantic-core` may build from source and slow validation significantly.
- If Go or SAM are missing locally, install them before running the product-service and infrastructure validation steps.

## Suggested Manual Flow

1. Hit `GET /products`
2. Hit `GET /users/login-url`
3. Register a user
4. Confirm the user in Cognito
5. Create a product as an admin
6. Add an item to basket
7. Submit an order with `tok_approved`
8. Submit an order with `tok_fail` and confirm compensation
