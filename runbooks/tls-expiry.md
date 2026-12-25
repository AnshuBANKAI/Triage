# Expired TLS certificate
## Symptoms
Webhooks are rejected. Logs show ERR_CERT_EXPIRED in notify-service.
## Root cause
Automatic renewal failed.
## Fix
Renew the certificate and alert on expiry.
