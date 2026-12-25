# DNS resolution failure
## Symptoms
Intermittent 502 responses. Logs show ERR_DNS_LOOKUP in gateway-service.
## Root cause
The resolver is overloaded.
## Fix
Cache DNS and add resolvers.
