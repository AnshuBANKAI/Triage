# Database connection pool exhaustion
## Symptoms
Requests hang, then fail with ERR_DB_POOL_EXHAUSTED in order-service.
## Root cause
Connections are not released, often after a long-running transaction.
## Fix
Find idle-in-transaction sessions, then restart the affected pods.
