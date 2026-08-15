# Quick Reference: Copy-Paste Deployment Steps

## 🎯 TL;DR Deployment Flow

### 1. Backend (Serverless) — 5 minutes
```
1. Go to console.catalyst.zoho.com
2. Click "New Project" → "Microservice"
3. Name: MarineTaxaAi-Backend
4. Runtime: Python 3.9+
5. Link GitHub repo (MarineTaxaAi)
6. Entry point: api.app:app
7. Paste BACKEND_ENV_TEMPLATE.txt vars
8. Click "Deploy to Development"
9. Test: GET https://<backend-url>/health
10. If OK, deploy to Production
11. Copy the production backend URL
```

### 2. Frontend (Slate) — 3 minutes
```
1. Create frontend repo (React/Vue/static)
2. In Catalyst, click Slate → "Create Deployment"
3. Name: MarineTaxaAi-Frontend
4. Link frontend GitHub repo
5. Framework: React + Vite (or your framework)
6. Paste FRONTEND_ENV_TEMPLATE.txt vars
7. Replace VITE_API_URL with backend URL from Step 1
8. Click "Deploy"
9. Wait for build
10. Copy the frontend URL
```

### 3. Post-Deploy (Serverless) — 2 minutes
```
1. Go back to Backend project
2. Update environment variables:
   - FRONTEND_URL = frontend URL from Step 2
   - BACKEND_URL = backend URL from Step 1
   - CORS_ORIGINS = frontend URL
3. Redeploy backend
```

### 4. Test Everything
```
curl https://<backend-url>/health
curl https://<backend-url>/config
curl https://<frontend-url>  (should load)
```

---

## 📋 Exact Environment Values to Paste

### Backend (into Catalyst Serverless → Environment Variables)
```
APP_NAME=MarineTaxaAi
APP_ENV=production
PORT=8080
CONFIDENCE_THRESHOLD=0.7
FRONTEND_URL=https://your-frontend-domain.com
BACKEND_URL=https://your-backend-domain.com
CORS_ORIGINS=https://your-frontend-domain.com
DATABASE_URL=postgresql://user:password@host:port/dbname
```

### Frontend (into Catalyst Slate → Environment Variables)
```
VITE_API_URL=https://your-backend-domain.com
```

**Replace placeholders with actual domains from Catalyst.**

---

## 🚀 After Both Are Deployed

Test endpoints from terminal:

```bash
# Test 1: Health check
curl https://<backend-url>/health

# Test 2: Config check
curl https://<backend-url>/config

# Test 3: Root endpoint
curl https://<backend-url>/

# Test 4: Predict (example)
curl -X POST https://<backend-url>/predict \
  -H "Content-Type: application/json" \
  -d '{"sequence": "ATGCGTACGTAGC", "confidence_threshold": 0.7}'
```

All should return HTTP 200 with JSON responses.

---

## ⚠️ Common Issues & Fixes

| Issue | Fix |
|-------|-----|
| `ModuleNotFoundError: api` | Entry point should be `api.app:app` |
| CORS error in browser | Add frontend domain to `CORS_ORIGINS` in backend env |
| Frontend can't reach API | Check `VITE_API_URL` matches backend domain exactly |
| Port mismatch | Catalyst automatically maps port 8080; don't change it |
| Model not found | Upload `models/edna_model.pkl` to backend project |

---

## 📞 Need Help?

- Catalyst Docs: https://docs.catalyst.zoho.com/
- Backend API Docs: https://<backend-url>/docs (auto-generated)
- Deployment Guide: CATALYST_DEPLOYMENT_STEPS.md (in this repo)
