# Stale search index
## Symptoms
New products cannot be found. Logs show ERR_INDEX_STALE in search-service.
## Root cause
The indexing job stopped.
## Fix
Restart the job and reindex.
