# Exchange rate feed failure
## Symptoms
Wrong prices in other currencies. Logs show ERR_FX_FEED_STALE in pricing-service.
## Root cause
The rate import failed.
## Fix
Rerun the import and alert on staleness.
