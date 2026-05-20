# DevSecOps and CI/CD

## CI Pipeline

The CI workflow performs:

- Python dependency install and unit tests
- Node dependency install and unit tests
- Go test execution
- SAM template validation
- Trivy filesystem scan

## CD Pipeline

The deploy workflow performs:

- OIDC-based AWS authentication
- `sam build`
- `sam deploy`
- Post-deploy health checks against `/products`

## Rollback Posture

- Deploy from tagged or branch revisions
- Re-deploy previous source revision for consistent rollback
- Use CloudFormation events and Lambda versions for emergency recovery

