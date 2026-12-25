# Message queue backlog
## Symptoms
Tracking updates are stale. Logs show ERR_QUEUE_BACKLOG in shipping-service.
## Root cause
Consumers crashed or are too few.
## Fix
Scale the consumers.
