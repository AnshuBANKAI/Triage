# Token validation failures
## Symptoms
Users are logged out at random. Logs show ERR_TOKEN_NOT_YET_VALID in auth-service.
## Root cause
Clock drift between hosts.
## Fix
Verify NTP sync and allow 30s of leeway.
