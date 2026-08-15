# Project Files Reference

Complete list of all files and what to do with each during deployment.

---

## Root Directory Files

| File | Purpose | Deploy to | Action |
|------|---------|-----------|--------|
| `app.py` | Local Streamlit dashboard | ❌ No | Local only, ignore |
| `requirements.txt` | Python dependencies | ✅ Backend | Catalyst auto-installs |
| `runtime.txt` | Python version spec | ✅ Backend | Catalyst reads |
| `netlify.toml` | Old Netlify config | ❌ No | Ignore (Catalyst native) |
| `species_taxonomy.csv` | Species classification data | ✅ Backend | Auto-included from repo |
| `README.md` | Project overview | 📖 Reference | Read before deploy |
| `INTEGRATED_SPECIES_CLASSIFICATION_README.md` | Integration guide | 📖 Reference | Read for context |
| `README_SPECIES_PREDICTOR.md` | Predictor docs | 📖 Reference | Reference docs |
| `TAXONOMIC_CLASSIFICATION_README.md` | Taxonomy docs | 📖 Reference | Reference docs |

---

## Catalyst-Specific Files (Deploy These!)

| File | Purpose | Deploy to | Notes |
|------|---------|-----------|-------|
| `catalyst.config.json` | Build configuration | ✅ Backend | Defines entry point & build |
| `.env.example` | Env template | 📖 Reference | Shows all required vars |
| `CATALYST_DEPLOYMENT_STEPS.md` | Full deployment guide | 📖 Reference | Step-by-step instructions |
| `QUICK_DEPLOY_REFERENCE.md` | TL;DR guide | 📖 Reference | 2-minute quick ref |
| `BACKEND_ENV_TEMPLATE.txt` | Copy-paste env vars | 📋 Use | Paste into Catalyst UI |
| `FRONTEND_ENV_TEMPLATE.txt` | Copy-paste frontend vars | 📋 Use | Paste into Catalyst UI |
| `API_TESTING_COMMANDS.md` | Test after deploy | 📖 Reference | Verify after deployment |
| `ARCHITECTURE_OVERVIEW.md` | System diagram | 📖 Reference | Understand the system |
| `DEPLOYMENT_READY.md` | Summary & checklist | 📖 Reference | Overview document |
| `README_CATALYST_SETUP.md` | API documentation | 📖 Reference | API endpoint reference |

---

## Backend Source Code (Auto-Deployed)

| File | Purpose | Path | Deploy to |
|------|---------|------|-----------|
| FastAPI app | Main backend service | `api/app.py` | ✅ Backend |
| ML pipeline | Species classifier | `scripts/ai_edna_pipeline.py` | ✅ Backend |
| Prediction module | Core inference | `scripts/predict_single.py` | ✅ Backend |
| ML model | Trained classifier | `models/edna_model.pkl` | ✅ Backend* |
| Training data | Labeled sequences | `models/labeled_sequences.csv` | ✅ Backend* |
| Taxonomy data | Species taxonomy | `species_taxonomy.csv` | ✅ Backend |

*Optional — If not in repo, upload to backend after deployment

---

## Data Files (Referenced by Backend)

| File | Purpose | Path | Must Exist | Notes |
|------|---------|------|-----------|-------|
| ML model | Classifier | `models/edna_model.pkl` | ✓ | Used by `/predict` endpoint |
| Taxonomy | Species info | `models/labeled_sequences.csv` | ✓ | Maps predictions to names |
| Species data | Taxonomy tree | `species_taxonomy.csv` | Optional | If not needed, leave empty |

**Important:** If these files are >10MB, consider uploading separately to backend after deployment.

---

## Frontend Project (Create Separately!)

| Component | Purpose | Create | Platform |
|-----------|---------|--------|----------|
| Frontend UI | Web interface | ✅ Create new | Slate |
| Source repo | Git project | ✅ Create new | GitHub |
| API client | Call backend | ✅ Build in app | React/Vue/etc |
| Package config | Dependencies | ✅ Create | npm/yarn |

**Note:** Frontend not included in this repo. You create it separately using:
- React + Vite
- Next.js
- Vue
- Or any web framework you prefer

**Minimum requirement:** Make API calls to `${VITE_API_URL}/predict`

---

## Deployment Checklist

### Before Backend Deployment
```
□ Python version: 3.9+ (check runtime.txt)
□ requirements.txt has all dependencies
□ models/edna_model.pkl exists OR you have copy
□ models/labeled_sequences.csv exists
□ No secrets in .env.example
□ GitHub repo is public
□ api/app.py imports without errors
```

### Before Frontend Deployment
```
□ Frontend repo created on GitHub
□ package.json or equivalent exists
□ VITE_API_URL env var handled
□ API call implemented to /predict
□ UI displays responses correctly
```

### After Both Deployed
```
□ Backend domain noted
□ Frontend domain noted
□ Environment variables synced
□ /health endpoint returns 200
□ /predict endpoint works
□ Frontend → Backend API calls succeed
□ No CORS errors
□ Database connection working (if applicable)
```

---

## Files to Include in GitHub Push

### Essential (Must Have)
```
api/
  └─ app.py ..................... Backend FastAPI service
scripts/
  ├─ ai_edna_pipeline.py ........ ML pipeline
  └─ predict_single.py .......... Prediction module
models/
  ├─ edna_model.pkl ............ ML model (if <100MB)
  └─ labeled_sequences.csv ..... Taxonomy data
requirements.txt ............... Dependencies
runtime.txt .................... Python version
catalyst.config.json ........... Build config
```

### Optional (Nice to Have)
```
.env.example ..................... Env template
species_taxonomy.csv ............. Species data
README_CATALYST_SETUP.md ......... API docs
CATALYST_DEPLOYMENT_STEPS.md ..... Deploy guide
```

### Don't Include
```
results/ ........................ Output files
data/ ......................... FASTQ files (too large)
.env (actual) .................. Never commit secrets!
__pycache__ .................... Python cache
.git ........................... Repo metadata
```

---

## Large Files Handling

If files are too large for GitHub:

### Option 1: Git LFS (Git Large File Storage)
```bash
git lfs install
git lfs track "*.pkl"
git lfs track "*.fastq"
git add .gitattributes
git push
```

### Option 2: Upload After Deployment
```
1. Deploy without large files
2. SSH into backend (if available)
3. Upload models manually
4. Restart service
```

### Option 3: S3/Cloud Storage
```
1. Store models in S3
2. Download at startup
3. Add S3_URL to env vars
4. Backend fetches on startup
```

---

## For Reference: File Descriptions

### api/app.py
- **What:** FastAPI backend service
- **Runs:** On Catalyst Serverless
- **Endpoints:** /health, /config, /predict, /docs
- **Dependencies:** fastapi, uvicorn, scikit-learn, pandas, pydantic
- **Status:** ✅ Catalyst-ready

### scripts/ai_edna_pipeline.py
- **What:** ML model training/inference pipeline
- **Class:** `KnownSpeciesClassifier`
- **Methods:** `predict()`, `load()`, `save()`
- **Used by:** api/app.py
- **Status:** ✅ Integrated with backend

### scripts/predict_single.py
- **What:** Single sequence prediction
- **Used by:** AI pipeline
- **Status:** ✅ Integrated

### models/edna_model.pkl
- **What:** Pre-trained scikit-learn classifier
- **Size:** Check your local file
- **Required:** Yes
- **Load by:** KnownSpeciesClassifier.load()

### models/labeled_sequences.csv
- **What:** Training data with labels
- **Columns:** sequence, species, confidence
- **Used by:** Model training & inference
- **Required:** Yes

### species_taxonomy.csv
- **What:** Full species taxonomy
- **Columns:** species, domain, phylum, class, order, family, genus, species
- **Used by:** Backend to enrich predictions
- **Required:** Optional

### requirements.txt
- **What:** Python dependencies
- **Used by:** `pip install -r requirements.txt`
- **Updated for:** python-dotenv, CORS support
- **Status:** ✅ Catalyst-compatible

### catalyst.config.json
- **What:** Catalyst build configuration
- **Defines:** Entry point, build command, runtime
- **Example:** `entry: api.app:app`
- **Status:** ✅ Ready to use

---

## File Sizes (Approximate)

Check these before deployment:

| File | Typical Size | Impact | Action |
|------|--------------|--------|--------|
| edna_model.pkl | 5-50 MB | Model accuracy | Include if <100MB |
| labeled_sequences.csv | 1-10 MB | Training data | Include |
| species_taxonomy.csv | <1 MB | Reference | Include |
| FASTQ files | 100+ MB | Data | ❌ Don't include |
| Python files | <5 MB | Code | Always include |

**Total recommended repo size: <200 MB**

---

## Status Check Before Deployment

```bash
# From project root, check everything:

# 1. Python files exist
ls -la api/app.py scripts/*.py models/*.csv

# 2. Dependencies list
cat requirements.txt | head -10

# 3. Catalyst config
cat catalyst.config.json

# 4. Env example
cat .env.example

# 5. Can import backend
python -c "from api.app import app; print('✓ Backend OK')"

# 6. Check file sizes
du -sh models/* data/*

# 7. Git status
git status
```

If all show green, you're ready to deploy! 🚀
