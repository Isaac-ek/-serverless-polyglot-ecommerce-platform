# Deployment Instructions

## Initial Setup

1. Configure AWS credentials for the target account.
2. Verify an SES sender identity in the chosen region.
3. Optionally create SSM parameters for Google social login client id and secret.
4. Update `samconfig.toml` or pass explicit parameter overrides.

## Deploy with Script

```bash
./scripts/deploy.sh
```

## Deploy Manually

```bash
sam build --template-file template.yaml
sam deploy \
  --stack-name ecommerce-platform-dev \
  --template-file .aws-sam/build/template.yaml \
  --resolve-s3 \
  --capabilities CAPABILITY_IAM CAPABILITY_NAMED_IAM CAPABILITY_AUTO_EXPAND \
  --parameter-overrides \
    ProjectName=ecommerce-platform \
    EnvironmentName=dev \
    VerifiedEmailSender=noreply@example.com
```

## Post-Deploy

1. Capture outputs for API URL, Cognito IDs, and hosted UI URL.
2. Seed sample products with `scripts/seed-sample-data.sh`.
3. Import the Postman collection and test flows.

