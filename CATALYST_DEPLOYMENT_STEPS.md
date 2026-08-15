# MarineTaxaAi — Zoho Catalyst Deployment Guide

Complete step-by-step deployment for backend (Serverless) and frontend (Slate).

---

## Phase 1: Backend Deployment (Serverless)

### Step 1: Prepare the Backend Repo

Upload this repository to your GitHub account or ensure it's accessible:
- URL: `https://github.com/YOUR_USERNAME/MarineTaxaAi`

Verify these key files exist:
- `api/app.py` — FastAPI entry point
- `requirements.txt` — dependencies
- `models/edna_model.pkl` — ML model (optional, can be uploaded later)
- `.env.example` — env template

### Step 2: Create Backend Project in Catalyst Serverless

1. Go to: `https://console.catalyst.zoho.com/`
2. Select your workspace (or create a new one)
3. Click **New Project** → **Microservice**
4. Name it: `MarineTaxaAi-Backend`
5. Choose runtime: **Python 3.9+**
6. Select **Git Integration** and link your GitHub repo
7. Select branch: `main`

### Step 3: Configure Backend Entry Point

In Catalyst Serverless settings:
- Runtime: Python
- Entry point: `api.app:app`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn api.app:app --host 0.0.0.0 --port 8080`

### Step 4: Add Backend Environment Variables

In Catalyst Console → Backend Project → Settings → Environment Variables, add:

```bash
# Basic app config
APP_NAME=MarineTaxaAi
APP_ENV=production
PORT=8080
CONFIDENCE_THRESHOLD=0.7

# CORS and URLs (update these after frontend deployment)
FRONTEND_URL=https://your-frontend-domain.com
BACKEND_URL=https://your-backend-domain.com
CORS_ORIGINS=https://your-frontend-domain.com

# Database connection (add your actual connection string)
DATABASE_URL=postgresql://user:password@host:port/dbname
```

**Note:** Replace placeholders with real values:
- `FRONTEND_URL` = your Slate deployment domain (you'll get this after Step 6)
- `BACKEND_URL` = your Serverless deployment domain (Catalyst gives this after deploy)
- `DATABASE_URL` = your actual database connection string

### Step 5: Deploy Backend

1. In Catalyst Console, click **Deploy to Development** (first)
2. Test endpoint: `https://<your-backend-domain>/health`
3. Expected response:
   ```json
   {"status": "ok", "service": "MarineTaxaAi", "environment": "production"}
   ```
4. Once verified, click **Deploy to Production**

**Copy the production backend domain from Catalyst** — you'll need it for frontend env.

---

## Phase 2: Frontend Deployment (Slate)

### Step 6: Prepare Frontend Repo

Create a simple frontend repo (or use an existing one). It can be:
- React + Vite
- Next.js
- Static HTML + JS

Minimum requirements:
- Call the backend API at `/predict`
- Accept `VITE_API_URL` or `NEXT_PUBLIC_API_URL` from env

### Step 7: Create Frontend Project in Catalyst Slate

1. Go to: `https://console.catalyst.zoho.com/` → **Slate**
2. Click **Create Deployment**
3. Name: `MarineTaxaAi-Frontend`
4. Select **Repository**: Link your frontend GitHub repo
5. Select **Branch**: `main`
6. Select **Framework**: 
   - If React: **React + Vite**
   - If Next.js: **Next.js**
   - If static: **Static**

### Step 8: Add Frontend Environment Variables

In Catalyst Slate Console → Frontend Deployment → Environment Variables, add:

```bash
# Backend API URL (from Step 5)
VITE_API_URL=https://your-backend-domain.com
# OR for Next.js:
NEXT_PUBLIC_API_URL=https://your-backend-domain.com
```

Replace `https://your-backend-domain.com` with the actual backend domain from Step 5.

### Step 9: Deploy Frontend

1. In Catalyst Slate, click **Deploy**
2. Wait for build to complete (usually 2-5 minutes)
3. Copy the frontend domain from Catalyst
4. Test in browser: `https://<your-frontend-domain>`

---

## Phase 3: Post-Deployment Verification

### Step 10: Update Backend Env with Frontend URL

Now that you have both deployed domains:

1. Go back to Backend Project → Settings → Environment Variables
2. Update these values:
   ```bash
   FRONTEND_URL=https://<your-frontend-domain>
   BACKEND_URL=https://<your-backend-domain>
   CORS_ORIGINS=https://<your-frontend-domain>
   ```
3. Save and redeploy the backend (or restart the service)

### Step 11: Test Full Integration

From your frontend browser console or API test tool:

**Test 1: Backend health**
```bash
curl https://<your-backend-domain>/health
```
Expected: `{"status": "ok", ...}`

**Test 2: Backend config**
```bash
curl https://<your-backend-domain>/config
```
Expected: Returns environment config

**Test 3: Predict API**
```bash
curl -X POST https://<your-backend-domain>/predict \
  -H "Content-Type: application/json" \
  -d '{"sequence": "ATGCGTACGTAGCTAGCTAGC", "confidence_threshold": 0.7}'
```
Expected: JSON with prediction results

**Test 4: Frontend calls backend**
Open frontend in browser, use browser dev tools to verify API calls reach the backend.

---

## Environment Variables Reference

### Backend (Serverless)

| Variable | Value | Notes |
|----------|-------|-------|
| `APP_NAME` | `MarineTaxaAi` | Service name |
| `APP_ENV` | `production` | Environment mode |
| `PORT` | `8080` | Server port |
| `CONFIDENCE_THRESHOLD` | `0.7` | ML model confidence threshold |
| `FRONTEND_URL` | `https://your-frontend-domain.com` | Frontend deployment domain |
| `BACKEND_URL` | `https://your-backend-domain.com` | Backend deployment domain |
| `CORS_ORIGINS` | `https://your-frontend-domain.com` | CORS allowed origins |
| `DATABASE_URL` | `postgresql://...` | Database connection string |

### Frontend (Slate)

| Variable | Value | Notes |
|----------|-------|-------|
| `VITE_API_URL` or `NEXT_PUBLIC_API_URL` | `https://your-backend-domain.com` | Backend API URL (framework-dependent) |

---

## Deployment Checklist

### Before Backend Deployment
- [ ] GitHub repo has `api/app.py`
- [ ] `requirements.txt` includes all dependencies
- [ ] `models/edna_model.pkl` exists (or will be uploaded)
- [ ] `.env.example` is in repo root

### Backend Deployment
- [ ] Created Serverless project in Catalyst
- [ ] Linked GitHub repo
- [ ] Set Python runtime
- [ ] Added all env variables
- [ ] Deployed to Development
- [ ] Tested `/health` endpoint
- [ ] Deployed to Production
- [ ] Copied backend domain

### Frontend Deployment
- [ ] Frontend repo ready with API integration
- [ ] Created Slate deployment in Catalyst
- [ ] Linked GitHub repo
- [ ] Selected correct framework
- [ ] Added `VITE_API_URL` or `NEXT_PUBLIC_API_URL`
- [ ] Deployed frontend
- [ ] Copied frontend domain

### Post-Deployment
- [ ] Updated backend env with frontend URL
- [ ] Tested `/health` from backend
- [ ] Tested `/predict` endpoint
- [ ] Tested frontend → backend API call
- [ ] Verified CORS is working
- [ ] Verified database connection (if applicable)

---

## Troubleshooting

### Backend won't start
**Error:** `ModuleNotFoundError: No module named 'api'`
- Solution: Ensure entry point is `api.app:app` (not `app:app`)

### CORS errors in browser
**Error:** `Access-Control-Allow-Origin` missing
- Solution: Update `CORS_ORIGINS` env variable in backend with your frontend domain

### Frontend can't reach backend
**Error:** `Failed to fetch https://...` from browser
- Solution: Verify `VITE_API_URL` or `NEXT_PUBLIC_API_URL` is set correctly and points to actual backend domain

### Model loading fails
**Error:** `FileNotFoundError: models/edna_model.pkl`
- Solution: Upload model file to backend; ensure path is relative to app root

---

## Support

For Catalyst-specific issues:
- Docs: `https://docs.catalyst.zoho.com/`
- Community: `https://forums.catalyst.zoho.com/`
- Email: `support@zohocatalyst.com`

For MarineTaxaAi-specific issues:
- Backend README: [README_CATALYST_SETUP.md](README_CATALYST_SETUP.md)
- API docs: `https://<your-backend-domain>/docs` (Swagger UI)
