# Worker out of memory
## Symptoms
Uploads fail for large files. Logs show ERR_OOM_KILLED in image-service.
## Root cause
Images are decoded fully in memory.
## Fix
Stream processing and cap upload size.
