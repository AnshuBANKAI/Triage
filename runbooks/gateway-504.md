# Payment gateway timeouts
## Symptoms
Checkout fails intermittently with HTTP 504. Logs show ERR_GATEWAY_504 in payment-service.
## Root cause
The payment provider responds slower than our 3s client timeout.
## Fix
Check the provider status page. Retry only with an idempotency key, to avoid double charges.
