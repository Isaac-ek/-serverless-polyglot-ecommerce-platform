# Step Functions Saga

## Workflow

1. Validate order
2. Reserve inventory
3. Process payment
4. Confirm order
5. Notify customer

## Compensation

If payment fails:

1. Release inventory
2. Mark the order as cancelled due to payment failure
3. Emit rollback-oriented `PaymentFailed` detail

## Cost Optimization

- Small state count
- Conservative retry policy
- No polling loops
- No callback tasks

## Transition Math

Successful order:

- 5 state transitions

Payment failure:

- 5 forward/compensation transitions before fail termination path

To stay under 4,000 transitions/month:

- Keep successful order volume around 800/month or less per active environment
- Use a single always-on environment when operating inside the tightest cost envelope

