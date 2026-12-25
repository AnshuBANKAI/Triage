# Object storage permission denied
## Symptoms
Attachments fail to upload. Logs show ERR_STORAGE_DENIED in media-service.
## Root cause
A policy change removed write access.
## Fix
Restore the role policy.
