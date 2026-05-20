#!/usr/bin/env bash
set -euo pipefail

STACK_NAME="${STACK_NAME:-ecommerce-platform-dev}"
REGION="${AWS_REGION:-us-east-1}"

echo "Use CloudFormation change history to select the last known good template/version."
echo "Example rollback flow:"
echo "1. aws cloudformation describe-stacks --stack-name ${STACK_NAME} --region ${REGION}"
echo "2. aws lambda list-versions-by-function --function-name <function-name> --region ${REGION}"
echo "3. aws lambda update-alias --function-name <function-name> --name live --function-version <good-version> --region ${REGION}"
echo "4. Re-run sam deploy against the tagged release or previous commit."

