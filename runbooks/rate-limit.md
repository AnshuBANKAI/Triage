# Email provider rate limiting
## Symptoms
Emails are delayed. Logs show ERR_RATE_LIMITED in email-service.
## Root cause
A bulk job exceeds the send quota.
## Fix
Queue and back off.
