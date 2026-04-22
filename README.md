# Agon API — FastAPI + Groq (Free)

## Setup (2 minutes)

### 1. Get Free Groq API Key
Go to https://console.groq.com → Sign up → API Keys → Create key
Copy the key starting with `gsk_...`

### 2. Install & Run
```bash
pip install fastapi uvicorn groq

# Set your key
export GROQ_API_KEY=gsk_your_key_here   # Mac/Linux
set GROQ_API_KEY=gsk_your_key_here      # Windows

python api_server.py
```
Server runs at http://localhost:8000

### 3. Test with curl
```bash
curl -X POST http://localhost:8000/v1/answer \
  -H "Content-Type: application/json" \
  -d '{"query": "What is 10 + 15?", "assets": []}'

# Expected: {"output": "The sum is 25."}
```

### 4. Test in Postman
- Import `Agon_API_v2.postman_collection.json`
- Switch Agent: bottom-right → Desktop Agent
- Hit Send on "Level 1 — Exact Test Case"

### 5. Deploy & Submit to Agon
Deploy free on Railway:
1. Push to GitHub
2. Connect repo at railway.app
3. Add env var: GROQ_API_KEY=gsk_...
4. Copy your public URL → paste into Agon dashboard

## Expected Scores
| Metric  | Score    |
|---------|----------|
| Cosine  | ~95-100% |
| Jaccard | 100%     |
| Latency | <200ms   |
