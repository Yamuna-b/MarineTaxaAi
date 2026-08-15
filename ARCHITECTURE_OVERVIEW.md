# Architecture & System Overview

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Internet / Users                         │
└────────────────────────────┬────────────────────────────────────┘
                              │
                              ↓
                    ┌─────────────────────┐
                    │  Frontend (Slate)   │
                    │  React / Vue / HTML │
                    │   Web Application   │
                    └──────────┬──────────┘
                              │
                    HTTPS POST /predict
                    (DNA sequence data)
                              │
                              ↓
                  ┌──────────────────────────┐
                  │ Backend (Serverless)     │
                  │ FastAPI Python Service   │
                  │ 8 endpoints              │
                  ├──────────────────────────┤
                  │ /health → health check   │
                  │ /config → configuration │
                  │ /predict → ML inference  │
                  │ /docs → Swagger UI       │
                  └──────────┬───────────────┘
                              │
              ┌───────────────┼───────────────┐
              │               │               │
              ↓               ↓               ↓
         ┌─────────┐  ┌─────────────┐  ┌──────────┐
         │Database │  │ ML Model    │  │ Species  │
         │(Postgre │  │(scikit-learn│  │ Taxonomy │
         │SQL)     │  │ classifier) │  │ (CSV)    │
         └─────────┘  └─────────────┘  └──────────┘
```

---

## Deployment Topology

```
Your Workspace (Zoho Catalyst)
│
├── Serverless Project (Backend)
│   ├── Entry Point: api.app:app
│   ├── Runtime: Python 3.9+
│   ├── Source: GitHub (MarineTaxaAi repo)
│   ├── Deploy: Automatic from git push
│   └── Domain: https://your-backend-domain.com
│
├── Slate Project (Frontend)
│   ├── Framework: React/Vue/Static
│   ├── Source: GitHub (frontend repo)
│   ├── Deploy: Automatic from git push
│   └── Domain: https://your-frontend-domain.com
│
└── Database (External, User-Provided)
    ├── Type: PostgreSQL
    ├── Connection: DATABASE_URL env
    └── Location: Your database host
```

---

## Data Flow

### 1. User Opens Frontend
```
User Browser 
  ↓
Loads https://your-frontend-domain.com 
  ↓
Frontend reads VITE_API_URL from env 
  ↓
Frontend ready to send requests
```

### 2. User Submits DNA Sequence
```
User enters: ATGCGTACGTAGC... 
  ↓
Frontend validates input
  ↓
Frontend POSTs to /predict endpoint:
POST https://your-backend-domain.com/predict
{
  "sequence": "ATGCGTACGTAGC...",
  "confidence_threshold": 0.7
}
  ↓
CORS headers checked
  ↓
Request reaches backend
```

### 3. Backend Processes
```
Backend receives request
  ↓
Validates DNA sequence (must be ATGC only)
  ↓
Loads ML model from pickle file
  ↓
Extracts k-mer features from sequence
  ↓
Runs scikit-learn classifier
  ↓
Gets prediction + confidence score
  ↓
Queries taxonomy CSV for species info
  ↓
Returns JSON response
```

### 4. Frontend Displays Results
```
Frontend receives JSON response
  ↓
Parses prediction & taxonomy
  ↓
Displays:
- Species name
- Confidence score
- Full taxonomy (domain, phylum, class, order, family, genus, species)
- Processing time
```

---

## Environment Variables Flow

```
Deployment Time:
  ↓
User adds env vars in Catalyst console
  ↓
Catalyst injects into Python app at runtime
  ↓

Backend receives:
  - APP_NAME (display name)
  - APP_ENV (production/development)
  - FRONTEND_URL (for Link header)
  - BACKEND_URL (self-reference)
  - CORS_ORIGINS (which domains can call me)
  - DATABASE_URL (for data storage)
  - CONFIDENCE_THRESHOLD (ML config)

Frontend receives:
  - VITE_API_URL (where to find backend)
  
Used by:
  - Backend validates CORS origin
  - Backend connects to database
  - Frontend builds API URLs
  - Frontend displays config in UI
```

---

## Request/Response Examples

### Example 1: Healthy System
```
REQUEST (from browser):
GET https://backend-url.com/health
Accept: application/json

RESPONSE (200 OK):
{
  "status": "ok",
  "service": "MarineTaxaAi",
  "environment": "production"
}
```

### Example 2: Prediction
```
REQUEST (from frontend):
POST https://backend-url.com/predict
Content-Type: application/json
Origin: https://frontend-url.com

{
  "sequence": "ATGCGATACGTAGCTAGCTAGCATGCGATACGTAG",
  "confidence_threshold": 0.7
}

RESPONSE (200 OK):
{
  "sequence": "ATGCGATACGTAGCTAGCTAGCATGCGATACGTAG",
  "prediction": {
    "species": "Vibrio_parahaemolyticus",
    "confidence": 0.89,
    "taxonomy": {
      "domain": "Bacteria",
      "phylum": "Proteobacteria",
      "class": "Gammaproteobacteria",
      "order": "Vibrionales",
      "family": "Vibrionaceae",
      "genus": "Vibrio",
      "species": "V. parahaemolyticus"
    }
  },
  "processing_time_ms": 34
}
```

### Example 3: Error Case
```
REQUEST:
POST https://backend-url.com/predict
Content-Type: application/json

{
  "sequence": "ATGXXX",  ← Invalid!
  "confidence_threshold": 0.7
}

RESPONSE (400 Bad Request):
{
  "error": "Invalid DNA sequence",
  "details": "Sequence contains non-ATGC characters: X"
}
```

---

## File Dependencies

```
Frontend
  └─ Calls API at ${VITE_API_URL}/predict
     └─ Uses response to display results

Backend (api/app.py)
  ├─ Imports from scripts/ai_edna_pipeline.py
  │  └─ KnownSpeciesClassifier class
  │     ├─ Loads model from models/edna_model.pkl
  │     └─ Uses taxonomy from models/labeled_sequences.csv
  │
  ├─ Imports from scripts/predict_single.py
  │  └─ Core prediction logic
  │
  └─ Uses environment variables
     ├─ DATABASE_URL (for data storage)
     ├─ FRONTEND_URL (for CORS)
     ├─ CONFIDENCE_THRESHOLD (ML config)
     └─ CORS_ORIGINS (security)
```

---

## Security Model

```
Browser Origin Check
  ├─ Frontend makes request from https://frontend-url.com
  ├─ Browser sends Origin header
  ├─ Backend checks against CORS_ORIGINS env var
  ├─ If match → CORS headers allowed → request succeeds
  └─ If no match → request blocked by browser

HTTPS Enforcement
  ├─ All communication over HTTPS
  ├─ Certificates managed by Catalyst
  └─ No sensitive data in logs

Environment Isolation
  ├─ Dev vs Production environments separate
  ├─ Each has own env vars and database
  ├─ Secrets never in code (all via env vars)
  └─ GitHub repo has no secrets
```

---

## Scaling Considerations

```
Current Setup (Single Deployment):
┌─────────────────────────────┐
│ Catalyst Serverless         │
│ Single Instance             │
│ Auto-scales with load       │
│ Max ~1000 requests/minute   │
└─────────────────────────────┘

For Production Scale:
├─ Enable auto-scaling in Catalyst
├─ Set up database connection pooling
├─ Consider CDN for frontend
├─ Monitor logs for bottlenecks
└─ Use Catalyst load balancing
```

---

## Troubleshooting Guide

### "Frontend can't reach backend"
```
Checklist:
□ Backend deployed and running (check Catalyst logs)
□ VITE_API_URL set correctly in frontend
□ CORS_ORIGINS includes frontend domain in backend
□ No typos in URLs (case-sensitive!)
□ HTTPS on both URLs (not HTTP)

Fix:
1. Check /config endpoint
2. Verify CORS_ORIGINS in response
3. Check browser Network tab
4. Look for CORS error message
```

### "Prediction returns error"
```
Checklist:
□ Sequence contains only A, T, G, C
□ Confidence threshold is 0.0 - 1.0
□ Model file exists at models/edna_model.pkl
□ Taxonomy CSV exists at models/labeled_sequences.csv

Debug:
1. Check backend logs: https://backend-url/health
2. Try /config endpoint
3. Test with simple sequence: ATGC
```

### "Database connection fails"
```
Checklist:
□ DATABASE_URL is set in backend env
□ Format: postgresql://user:pass@host:port/db
□ Database server is running
□ Network allows connection from Catalyst

Debug:
1. Check /config shows database_connected
2. Verify connection string
3. Test locally first
```

---

## Next: Deployment

Ready to deploy? Follow these files in order:
1. **QUICK_DEPLOY_REFERENCE.md** (2-minute overview)
2. **CATALYST_DEPLOYMENT_STEPS.md** (detailed steps)
3. **API_TESTING_COMMANDS.md** (verify after deployment)

Then reference:
- **BACKEND_ENV_TEMPLATE.txt** (copy-paste env vars)
- **FRONTEND_ENV_TEMPLATE.txt** (copy-paste env vars)

Good luck! 🚀
