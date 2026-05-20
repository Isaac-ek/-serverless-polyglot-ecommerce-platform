PROJECT ?= ecommerce-platform
ENV ?= dev
STACK_NAME ?= $(PROJECT)-$(ENV)
AWS_REGION ?= us-east-1

.PHONY: test test-python test-node test-go validate build

validate:
	sam validate --lint --template-file template.yaml

build:
	sam build --template-file template.yaml

test: test-python test-node test-go

test-python:
	cd services/user-service && pytest -q
	cd services/order-service && pytest -q

test-node:
	cd services/basket-service && npm test

test-go:
	cd services/product-service && go test ./...
