#!/usr/bin/env bash
set -euo pipefail

PROJECT_NAME="${PROJECT_NAME:-ecommerce-platform}"
ENVIRONMENT="${ENVIRONMENT:-dev}"
STACK_NAME="${STACK_NAME:-${PROJECT_NAME}-${ENVIRONMENT}}"
REGION="${AWS_REGION:-us-east-1}"

sam build --template-file template.yaml
sam deploy \
  --stack-name "${STACK_NAME}" \
  --template-file .aws-sam/build/template.yaml \
  --resolve-s3 \
  --capabilities CAPABILITY_IAM CAPABILITY_NAMED_IAM CAPABILITY_AUTO_EXPAND \
  --region "${REGION}" \
  --parameter-overrides \
    ProjectName="${PROJECT_NAME}" \
    EnvironmentName="${ENVIRONMENT}" \
  --no-fail-on-empty-changeset

