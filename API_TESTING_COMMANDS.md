# API Testing Commands (Copy-Paste)

Use these commands after deployment to verify everything is working.

## 1. Health Check
```bash
curl https://<BACKEND_URL>/health
```

**Expected Response (200):**
```json
{"status": "ok", "service": "MarineTaxaAi", "environment": "production"}
```

---

## 2. Config Check
```bash
curl https://<BACKEND_URL>/config
```

**Expected Response (200):**
```json
{
  "app_name": "MarineTaxaAi",
  "environment": "production",
  "frontend_url": "https://<FRONTEND_URL>",
  "backend_url": "https://<BACKEND_URL>",
  "database_connected": true,
  "api_version": "1.0.0"
}
```

---

## 3. Root Endpoint
```bash
curl https://<BACKEND_URL>/
```

**Expected Response (200):**
```json
{
  "service": "MarineTaxaAi",
  "status": "online",
  "version": "1.0.0",
  "endpoints": {
    "health": "/health",
    "config": "/config",
    "predict": "/predict",
    "docs": "/docs"
  }
}
```

---

## 4. Predict API (Main Endpoint)

### Test with DNA sequence:
```bash
curl -X POST https://<BACKEND_URL>/predict \
  -H "Content-Type: application/json" \
  -d '{"sequence": "ATGCGTACGTAGCTAGCTAGCATGC", "confidence_threshold": 0.7}'
```

**Expected Response (200):**
```json
{
  "sequence": "ATGCGTACGTAGCTAGCTAGCATGC",
  "prediction": {
    "species": "Bacteria_sp_123",
    "confidence": 0.85,
    "taxonomy": {
      "domain": "Bacteria",
      "phylum": "Proteobacteria",
      "class": "Gammaproteobacteria"
    }
  },
  "processing_time_ms": 45
}
```

### Test with invalid sequence:
```bash
curl -X POST https://<BACKEND_URL>/predict \
  -H "Content-Type: application/json" \
  -d '{"sequence": "XXXX", "confidence_threshold": 0.7}'
```

**Expected Response (400):**
```json
{
  "error": "Invalid DNA sequence",
  "details": "Sequence contains non-ATGC characters"
}
```

---

## 5. Swagger API Documentation
Open in browser:
```
https://<BACKEND_URL>/docs
```

This gives you an interactive UI to test all endpoints.

---

## 6. CORS Test (from browser frontend)

```javascript
// In your frontend browser console
const response = await fetch('https://<BACKEND_URL>/health', {
  method: 'GET',
  headers: {
    'Content-Type': 'application/json'
  }
});

const data = await response.json();
console.log(data);
```

If you see CORS error, check backend env variable `CORS_ORIGINS`.

---

## 7. Full Integration Test

```bash
#!/bin/bash

BACKEND_URL="https://your-backend-domain.com"
FRONTEND_URL="https://your-frontend-domain.com"

echo "Testing Backend Health..."
curl -X GET $BACKEND_URL/health

echo "\n\nTesting Backend Config..."
curl -X GET $BACKEND_URL/config

echo "\n\nTesting Predict API..."
curl -X POST $BACKEND_URL/predict \
  -H "Content-Type: application/json" \
  -d '{"sequence": "ATGCGTACGTAGC", "confidence_threshold": 0.7}'

echo "\n\nTesting Frontend..."
curl -I $FRONTEND_URL

echo "\n\n✓ All tests complete!"
```

---

## Reference: Replace These

| Placeholder | Example | Where to Find |
|------------|---------|---------------|
| `<BACKEND_URL>` | `https://marineta-backend-xxx.catalystapp.com` | Catalyst Serverless console after deployment |
| `<FRONTEND_URL>` | `https://marineta-frontend-xxx.catalystapp.com` | Catalyst Slate console after deployment |
| `ATGCGTACGTAGC` | Your actual DNA sequence | From user input or database |
| `0.7` | Your confidence threshold | Environment variable `CONFIDENCE_THRESHOLD` |

---

## Troubleshooting Test Failures

| Symptom | Cause | Fix |
|---------|-------|-----|
| `curl: (7) Failed to connect` | Backend not running | Verify deployment in Catalyst console |
| `{"detail": "Not Found"}` | Wrong endpoint URL | Check URL spelling and `/path` |
| `503 Service Unavailable` | Serverless cold start | Wait 10 seconds, retry |
| `{"detail": "CORS error"}` | Frontend not whitelisted | Add frontend URL to `CORS_ORIGINS` env |
| `{"error": "Invalid sequence"}` | Bad DNA sequence | Use only ATGC characters |
| `{"error": "Model not found"}` | Model file missing | Upload `models/edna_model.pkl` to backend |

---

## Pro Tips

1. **Use Postman/Insomnia** for easier testing:
   - Create collection with all endpoints
   - Save variables for `<BACKEND_URL>` and `<FRONTEND_URL>`
   - Reuse across requests

2. **Check logs** in Catalyst console:
   - Go to Serverless project → Logs
   - See real-time requests and errors

3. **Use `/docs`** for interactive testing:
   - Open `https://<BACKEND_URL>/docs`
   - Click "Try it out" on any endpoint
   - No curl needed

4. **Monitor performance**:
   - Check `processing_time_ms` in responses
   - Should be <500ms for typical sequences

---

## Success Criteria

After all tests pass:
- ✓ `/health` returns `200 OK`
- ✓ `/config` shows correct env variables
- ✓ `/predict` accepts DNA and returns classification
- ✓ Frontend loads without errors
- ✓ Frontend can call backend API
- ✓ No CORS errors in browser console
- ✓ Database connection works (if configured)

You're done! 🎉
