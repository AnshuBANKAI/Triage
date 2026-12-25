# Inventory lock contention
## Symptoms
Orders fail during sales with ERR_LOCK_TIMEOUT in inventory-service.
## Root cause
Many updates wait on the same stock row.
## Fix
Shorten transactions and update rows in a consistent order.
