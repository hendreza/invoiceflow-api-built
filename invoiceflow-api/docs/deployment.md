# Deployment

## Local Docker Deployment

```bash
cp .env.example .env
docker compose up --build
```

## Environment Variables

| Variable | Purpose |
|---|---|
| `APP_NAME` | API name shown in docs |
| `APP_VERSION` | API version |
| `DATABASE_URL` | SQLAlchemy database URL |
| `SECRET_KEY` | JWT signing secret |
| `UPLOAD_DIR` | Uploaded Excel file storage |
| `GENERATED_PDF_DIR` | Generated PDF storage |

## Production Notes

For production, use:

- PostgreSQL instead of SQLite
- a strong `SECRET_KEY`
- restricted `CORS_ALLOWED_ORIGINS`
- HTTPS behind a reverse proxy
- Alembic migration revisions
- persistent storage for uploaded/generated files
- proper backups
- monitoring and logs
