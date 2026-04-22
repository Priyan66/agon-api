"""
Cherry Network - Agon Level 1 API
Stack: FastAPI + Groq (free, ultra-fast)
=====================================
Run:
    pip install fastapi uvicorn groq
    export GROQ_API_KEY=gsk_...
    python api_server.py

Get free API key: https://console.groq.com
"""

import re, os, time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from groq import Groq
import uvicorn

app = FastAPI(title="Agon API — Groq Edition")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────
# Models (Agon-spec format)
# ─────────────────────────────────────────
class QueryRequest(BaseModel):
    query: str
    assets: Optional[List[str]] = []

class QueryResponse(BaseModel):
    output: str   # Agon expects "output" key


# ─────────────────────────────────────────
# Instant math solver — 100% Jaccard score
# ─────────────────────────────────────────
def math_solver(query: str) -> str | None:
    q = query.lower()
    nums = [float(n) for n in re.findall(r'\d+\.?\d*', q)]
    if len(nums) < 2:
        return None

    a, b = nums[0], nums[1]
    fmt = lambda n: str(int(n)) if n == int(n) else str(round(n, 4))

    if re.search(r'\+|plus\b|add(ed)?\b|sum\b', q):
        return f"The sum is {fmt(a + b)}."
    if re.search(r'\-|minus\b|subtract(ed)?\b|difference\b', q):
        return f"The difference is {fmt(a - b)}."
    if re.search(r'\*|times\b|multiplied?\b|product\b', q):
        return f"The product is {fmt(a * b)}."
    if re.search(r'/|divided?\b|quotient\b', q):
        if b == 0:
            return "Division by zero is undefined."
        return f"The quotient is {fmt(a / b)}."

    return None


# ─────────────────────────────────────────
# Groq AI fallback (free, ~100ms latency)
# ─────────────────────────────────────────
SYSTEM_PROMPT = """You are a precise one-sentence answer bot.
Rules:
- Math addition    → "The sum is X."
- Math subtraction → "The difference is X."  
- Math multiply    → "The product is X."
- Math division    → "The quotient is X."
- Any other fact   → One direct sentence only.
Never add extra words, greetings, or explanations."""

_client = None

def get_groq():
    global _client
    if _client is None:
        key = os.getenv("GROQ_API_KEY")
        if not key:
            raise RuntimeError("GROQ_API_KEY not set. Get free key at https://console.groq.com")
        _client = Groq(api_key=key)
    return _client

def groq_answer(query: str, assets: list) -> str:
    user_msg = query
    if assets:
        user_msg += f"\nContext URLs: {', '.join(assets)}"

    resp = get_groq().chat.completions.create(
        model="llama-3.1-8b-instant",   # Free, fastest Groq model
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": user_msg}
        ],
        max_tokens=80,
        temperature=0.0,   # Deterministic = consistent scores
    )
    return resp.choices[0].message.content.strip()


# ─────────────────────────────────────────
# Main endpoint
# ─────────────────────────────────────────
@app.post("/v1/answer", response_model=QueryResponse)
async def answer(req: QueryRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query is empty")

    # 1. Instant math (0ms, 100% Jaccard)
    result = math_solver(req.query)

    # 2. Groq for everything else (~100ms, free)
    if result is None:
        result = groq_answer(req.query, req.assets or [])

    return QueryResponse(output=result)


@app.get("/health")
async def health():
    return {"status": "ok", "model": "llama-3.1-8b-instant (Groq)"}

@app.get("/")
async def root():
    return {
        "stack": "FastAPI + Groq (free)",
        "endpoint": "POST /v1/answer",
        "input":  {"query": "What is 10 + 15?", "assets": []},
        "output": {"output": "The sum is 25."}
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
