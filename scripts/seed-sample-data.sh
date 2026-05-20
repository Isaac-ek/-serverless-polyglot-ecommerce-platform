#!/usr/bin/env bash
set -euo pipefail

TABLE_NAME="${TABLE_NAME:?TABLE_NAME is required}"
AWS_REGION="${AWS_REGION:-us-east-1}"

aws dynamodb put-item --region "${AWS_REGION}" --table-name "${TABLE_NAME}" --item '{
  "PK": {"S":"PRODUCT"},
  "SK": {"S":"SKU#SKU-1001"},
  "entityType": {"S":"Product"},
  "sku": {"S":"SKU-1001"},
  "name": {"S":"Serverless Mug"},
  "nameNormalized": {"S":"serverless mug"},
  "category": {"S":"merch"},
  "price": {"N":"12.99"},
  "currency": {"S":"USD"},
  "inventory": {"N":"50"},
  "version": {"N":"1"},
  "createdAt": {"N":"1735689600"},
  "updatedAt": {"N":"1735689600"},
  "GSI1PK": {"S":"CATEGORY#MERCH"},
  "GSI1SK": {"S":"NAME#serverless mug#SKU#SKU-1001"},
  "GSI2PK": {"S":"SEARCH"},
  "GSI2SK": {"S":"serverless mug#SKU#SKU-1001"}
}'

