# MarineTaxaAi Catalyst setup

This project is now prepared for a Zoho Catalyst deployment with environment-driven configuration.

## Required environment variables

Add these in the Catalyst environment settings:

```bash
APP_NAME=MarineTaxaAi
APP_ENV=production
FRONTEND_URL=https://your-frontend-domain.com
BACKEND_URL=https://your-backend-domain.com
CORS_ORIGINS=https://your-frontend-domain.com,https://your-backend-domain.com
DATABASE_URL=postgresql://user:password@host:port/dbname
PORT=8080
CONFIDENCE_THRESHOLD=0.7
```

## Files added for deployment

- `.env.example` — local env template
- `catalyst.config.json` — deployment config scaffold
- `api/app.py` — API entry point with CORS and env config
- `requirements.txt` — dependency list including python-dotenv

## Deployment target

Use the FastAPI service from [api/app.py](api/app.py) as your Catalyst app entry point.

The app exposes:

- `GET /health`
- `GET /`
- `GET /config`
- `POST /predict`

## Example prediction request

```json
{
  "sequence": "ATGCGTACGTAGCTAGCTAGC",
  "confidence_threshold": 0.7
}
```

## Notes

- This keeps the Streamlit UI in [app.py](app.py) local-only; it is not the recommended production deployment target in Catalyst.
- Replace the URL placeholders with your real frontend and backend domains in Catalyst.
- Paste the database URL into `DATABASE_URL` once you have it from your database service.
