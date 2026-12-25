# Invoice PDF rendering failures
## Symptoms
Invoices are blank or missing. Logs show ERR_PDF_RENDER in billing-service.
## Root cause
A font is missing from the renderer image.
## Fix
Rebuild the image with the font.
