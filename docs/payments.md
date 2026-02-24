Payments (placeholder)

This project includes a minimal `payments` app with a `Payment` model to track payments.

Recommendations to integrate a production payment gateway (e.g. Stripe):

1. Create a payments service module that talks to Stripe using server-side webhooks.
2. Store payment provider keys in environment variables (e.g. STRIPE_API_KEY).
3. Implement webhook endpoints to securely confirm payment status and update `Payment` records.
4. Add a simple UI for recording manual payments and for initiating Stripe Checkout sessions.
5. Add tests for payment flow and webhook handling.

Note: This is intentionally light-weight; integrate a full payment gateway only after auditing requirements (refunds, receipts, reconciliation).
