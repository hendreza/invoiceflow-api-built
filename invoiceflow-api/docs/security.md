# Security

## Authentication

InvoiceFlow API uses JWT bearer authentication.

Protected endpoints require:

```txt
Authorization: Bearer <access_token>
```

## Passwords

Passwords are hashed using Passlib with bcrypt.

## File Upload Safety

The import endpoint only accepts `.xlsx` files. Uploaded files are renamed using a UUID prefix before storage.

## Environment Secrets

Do not commit `.env` files. Use `.env.example` as a safe template.

## Production Checklist

- Replace the default `SECRET_KEY`
- Restrict CORS origins
- Use HTTPS
- Use a production database
- Add rate limiting to auth routes
- Store files in durable object storage if running multiple containers
