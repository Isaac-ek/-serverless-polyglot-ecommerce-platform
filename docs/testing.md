# Testing Strategy

## CI Checks

- Python unit tests
- Node unit tests
- Go unit tests
- SAM template validation
- Trivy filesystem scan

Run basket tests with:

```bash
cd services/basket-service
npm test
```

## Recommended Additional Tests

- Contract tests for API Gateway request/response behavior
- Local `sam local start-api` smoke tests
- Event replay tests for order saga edge cases
- Load tests kept intentionally small to preserve free-tier posture

## High-Value Scenarios

1. User registers and profile record is created by PostConfirmation trigger.
2. Admin creates a product and public users can list/search it.
3. Authenticated user updates basket and TTL is refreshed.
4. Order with `tok_approved` completes and email is sent.
5. Order with `tok_fail` rolls back inventory and lands in compensated state.
