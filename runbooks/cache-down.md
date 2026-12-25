# Cache unavailable
## Symptoms
Product pages are slow. Logs show ERR_CACHE_UNAVAILABLE in catalog-service.
## Root cause
The cache node restarted.
## Fix
Restore the node and warm the cache.
