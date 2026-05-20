## Summary

- What changed
- Why it changed

## Validation

- [ ] `pytest -q services/user-service/tests`
- [ ] `pytest -q services/order-service/tests`
- [ ] `npm test` in `services/basket-service`
- [ ] `go test ./...` in `services/product-service`
- [ ] `sam validate --lint --template-file template.yaml`
- [ ] `sam build --template-file template.yaml`

## Deployment Notes

- Required parameter overrides:
- Post-deploy smoke checks run:
- Rollback concern areas:
