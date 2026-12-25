# Failed schema migration
## Symptoms
Profile save returns 500. Logs show ERR_COLUMN_MISSING in profile-service.
## Root cause
Code deployed before the migration.
## Fix
Run the migration or roll back.
