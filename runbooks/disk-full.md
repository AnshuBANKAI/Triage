# Disk full on log volume
## Symptoms
Exports fail to save. Logs show ERR_DISK_FULL in report-service.
## Root cause
Logs are not rotated.
## Fix
Rotate logs and expand the volume.
