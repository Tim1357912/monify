import openai
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime, timedelta
import os
import httpx

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.transaction import Transaction, TransactionType
from sqlalchemy import select, func
from app.core.config import settings

router = APIRouter()

class CategorizeRequest(BaseModel):
    description: str
    amount: float

class ChatRequest(BaseModel):
    message: str


@router.get("/health")
async def ai_health():
    """Report AI provider configuration and quick availability checks."""
    providers = []
    # Ollama check
    ollama_ok = False
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            r = await client.get(f"{settings.OLLAMA_HOST}/api/tags")
            ollama_ok = r.status_code == 200
    except Exception:
        ollama_ok = False
    providers.append({
        "name": "ollama",
        "host": settings.OLLAMA_HOST,
        "model": settings.OLLAMA_MODEL,
        "available": ollama_ok,
    })

    # HF check
    hf_ok = bool(settings.HF_API_TOKEN)
    providers.append({
        "name": "huggingface",
        "token_present": hf_ok,
    })

    # OpenAI check (not free; used only as last fallback if configured)
    openai_ok = bool(settings.OPENAI_API_KEY or os.getenv("OPENAI_API_KEY"))
    providers.append({
        "name": "openai",
        "key_present": openai_ok,
    })

    return {
        "mode": settings.AI_PROVIDER,
        "order": ["ollama", "huggingface", "openai", "fallback"],
        "providers": providers,
    }

# Helper functions to call free AI providers
async def _ollama_chat(prompt: str, system: Optional[str] = None) -> Optional[str]:
    """Call local Ollama server if available."""
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            payload = {
                "model": settings.OLLAMA_MODEL,
                "messages": [
                    *( [{"role": "system", "content": system}] if system else [] ),
                    {"role": "user", "content": prompt},
                ],
                "stream": False,
            }
            resp = await client.post(f"{settings.OLLAMA_HOST}/v1/chat/completions", json=payload)
            if resp.status_code == 200:
                data = resp.json()
                return data.get("choices", [{}])[0].get("message", {}).get("content")
    except Exception as e:
        print(f"Ollama call failed: {e}")
    return None


async def _hf_inference(prompt: str, system: Optional[str] = None) -> Optional[str]:
    """Call Hugging Face Inference API (text generation), requires free token.
    Uses a small, fast, permissive model by default to fit free tier.
    """
    token = settings.HF_API_TOKEN
    if not token:
        return None
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            headers = {
                "Authorization": f"Bearer {token}",
                "X-Wait-For-Model": "true",
            }
            # Default to a tiny, fast model for reliability on free tier
            model = os.getenv("HF_CHAT_MODEL", "TinyLlama/TinyLlama-1.1B-Chat-v1.0")
            payload = {
                "inputs": (
                    ((system + "\n\n") if system else "") + prompt
                ),
                "parameters": {
                    "max_new_tokens": 128,
                    "temperature": 0.4,
                    "do_sample": True,
                    "return_full_text": False,
                },
            }
            resp = await client.post(f"https://api-inference.huggingface.co/models/{model}", headers=headers, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, list) and data:
                    # Some models return list of objects with generated_text or text
                    if isinstance(data[0], dict):
                        return data[0].get("generated_text") or data[0].get("text")
                    if isinstance(data[0], str):
                        return data[0]
                if isinstance(data, dict) and "generated_text" in data:
                    return data.get("generated_text")
            else:
                # Often first request returns 503 while model loads; X-Wait-For-Model tries to mitigate
                print(f"HF inference non-200: {resp.status_code} {resp.text[:200]}")
    except Exception as e:
        print(f"HuggingFace call failed: {e}")
    return None


def _provider_sequence() -> list[str]:
    mode = (settings.AI_PROVIDER or "auto").lower()
    if mode in ("hf", "huggingface"):
        return ["hf"]
    if mode == "ollama":
        return ["ollama"]
    if mode == "openai":
        return ["openai"]
    # default auto order: local -> free cloud -> paid
    return ["ollama", "hf", "openai"]


async def _first_reply(user_prompt: str, system: Optional[str]) -> Optional[str]:
    for prov in _provider_sequence():
        if prov == "ollama":
            try:
                r = await _ollama_chat(user_prompt, system)
                if r:
                    return r
            except Exception:
                pass
        elif prov in ("hf", "huggingface"):
            r = await _hf_inference(user_prompt, system)
            if r:
                return r
        elif prov == "openai":
            try:
                api_key = os.getenv("OPENAI_API_KEY") or settings.OPENAI_API_KEY
                if api_key:
                    client = openai.OpenAI(api_key=api_key)
                    response = client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[
                            {"role": "system", "content": system or ""},
                            {"role": "user", "content": user_prompt},
                        ],
                        max_tokens=200,
                        temperature=0.7,
                    )
                    return response.choices[0].message.content.strip()
            except Exception as e:
                print(f"OpenAI call failed: {e}")
                continue
    return None


# Enhanced transaction categorization using free AI with fallbacks
@router.post("/categorize")
async def categorize_transaction(
    req: CategorizeRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Enhanced: return a guessed category using free AI (Ollama/HF) or rule-based fallback."""
    text = (req.description or "").lower()
    
    # Rule-based fallback for common categories
    if any(k in text for k in ["salary", "gaji", "payroll", "income", "wage"]):
        category = "Salary"
    elif any(k in text for k in ["rent", "sewa", "apartment", "house", "home"]):
        category = "Housing"
    elif any(k in text for k in ["grocery", "belanja", "market", "food", "supermarket"]):
        category = "Groceries"
    elif any(k in text for k in ["fuel", "transport", "grab", "gojek", "bus", "train", "gas", "parking"]):
        category = "Transport"
    elif any(k in text for k in ["restaurant", "dinner", "lunch", "meal", "coffee", "cafe"]):
        category = "Dining"
    elif any(k in text for k in ["movie", "cinema", "entertainment", "concert", "game", "subscription"]):
        category = "Entertainment"
    elif any(k in text for k in ["doctor", "hospital", "medicine", "health", "medical"]):
        category = "Healthcare"
    elif any(k in text for k in ["clothing", "shirt", "shoes", "dress", "shopping"]):
        category = "Shopping"
    elif any(k in text for k in ["utility", "electricity", "water", "internet", "phone"]):
        category = "Utilities"
    elif any(k in text for k in ["education", "school", "tuition", "book", "course"]):
        category = "Education"
    elif any(k in text for k in ["gift", "donation", "charity"]):
        category = "Gifts/Donations"
    elif any(k in text for k in ["travel", "flight", "hotel", "vacation"]):
        category = "Travel"
    elif any(k in text for k in ["investment", "stock", "saving", "deposit"]):
        category = "Investment"
    else:
        # Try configured providers in order
        system = (
            "You are a financial expert that categorizes personal finance transactions. "
            "Reply with only one category name (e.g., Salary, Groceries, Transport, Dining, "
            "Entertainment, Healthcare, Shopping, Utilities, Education, Gifts/Donations, Travel, Investment, Other)."
        )
        user_prompt = (
            f"Categorize this transaction: '{req.description}' (Amount: {req.amount}). "
            "Reply with only the category name."
        )
        resp = await _first_reply(user_prompt, system)
        category = resp.strip().splitlines()[0] if resp else "Other"
    
    return {"category": category, "confidence": 0.8 if "client" in locals() else 0.9}

# Enhanced AI chatbot
@router.post("/chat")
async def ai_chat(
    req: ChatRequest,
    current_user: User = Depends(get_current_active_user)
):
    """Enhanced: AI chatbot prefers free providers (Ollama/HF) with graceful fallbacks."""
    system = (
        "You are a financial advisor assistant. Answer briefly in Indonesian. "
        "Give practical tips for budgeting, saving, and managing expenses when relevant."
    )
    reply = await _first_reply(req.message, system)
    # Final fallback
    if not reply:
        reply = (
            f"Saya menerima pertanyaan Anda: {req.message}. Untuk mendapatkan saran keuangan yang lebih lengkap, "
            "harap hubungi penasihat keuangan profesional."
        )
    
    # Generate financial tips based on common scenarios
    tips = [
        "Catat semua transaksi harian untuk mendapatkan gambaran yang akurat tentang pengeluaran Anda",
        "Gunakan aturan 50/30/20: 50% untuk kebutuhan, 30% untuk keinginan, 20% untuk tabungan",
        "Bangun dana darurat sebesar 3-6 kali pengeluaran bulanan Anda",
        "Periksa pengeluaran bulanan untuk langganan yang tidak digunakan",
        "Gunakan budget kategori untuk mengontrol pengeluaran"
    ]
    
    return {
        "reply": reply,
        "tips": tips
    }

# Enhanced cashflow prediction with trend analysis
@router.get("/predict-cashflow")
async def predict_cashflow(
    period: str = "month",
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Enhanced: Cashflow prediction with trend analysis."""
    now = datetime.utcnow()
    
    # Determine analysis period
    if period == "week":
        days = 7
        prediction_periods = 4  # Last 4 weeks
    elif period == "year":
        days = 365
        prediction_periods = 3  # Last 3 years
    else:  # month
        days = 30
        prediction_periods = 6  # Last 6 months
    
    start = now - timedelta(days=days * prediction_periods)
    
    # Get income and expense data
    q_income = select(func.sum(Transaction.amount)).where(
        Transaction.user_id == current_user.id,
        Transaction.type == TransactionType.INCOME,
        Transaction.date >= start,
        Transaction.date <= now,
    )
    q_expense = select(func.sum(Transaction.amount)).where(
        Transaction.user_id == current_user.id,
        Transaction.type == TransactionType.EXPENSE,
        Transaction.date >= start,
        Transaction.date <= now,
    )
    
    inc = (await db.execute(q_income)).scalar() or 0.0
    exp = (await db.execute(q_expense)).scalar() or 0.0
    
    # Calculate average and trend
    avg_income = inc / prediction_periods
    avg_expense = exp / prediction_periods
    net = avg_income - avg_expense
    
    # Simple trend analysis (comparing last period with previous)
    mid_point = start + timedelta(days=(days * prediction_periods) / 2)
    
    q_income_first = select(func.sum(Transaction.amount)).where(
        Transaction.user_id == current_user.id,
        Transaction.type == TransactionType.INCOME,
        Transaction.date >= start,
        Transaction.date < mid_point,
    )
    q_income_second = select(func.sum(Transaction.amount)).where(
        Transaction.user_id == current_user.id,
        Transaction.type == TransactionType.INCOME,
        Transaction.date >= mid_point,
        Transaction.date <= now,
    )
    
    income_first = (await db.execute(q_income_first)).scalar() or 0.0
    income_second = (await db.execute(q_income_second)).scalar() or 0.0
    
    trend = "stable"
    if income_second > income_first * 1.1:
        trend = "increasing"
    elif income_second < income_first * 0.9:
        trend = "decreasing"
    
    return {
        "period": period,
        "projected_net_cashflow": float(net),
        "average_monthly_income": float(avg_income),
        "average_monthly_expense": float(avg_expense),
        "trend": trend,
        "confidence": 0.7
    }

# New endpoint for personalized financial insights
@router.get("/insights")
async def get_financial_insights(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate personalized financial insights based on user's transaction history."""
    now = datetime.utcnow()
    three_months_ago = now - timedelta(days=90)
    
    # Get user's transaction data
    q_transactions = select(Transaction).where(
        Transaction.user_id == current_user.id,
        Transaction.date >= three_months_ago,
        Transaction.date <= now,
    )
    result = await db.execute(q_transactions)
    transactions = result.scalars().all()
    
    # Categorize transactions
    category_spending = {}
    total_expense = 0.0
    total_income = 0.0
    
    for transaction in transactions:
        if transaction.type == TransactionType.EXPENSE:
            total_expense += transaction.amount
            category = transaction.category
            if category in category_spending:
                category_spending[category] += transaction.amount
            else:
                category_spending[category] = transaction.amount
        elif transaction.type == TransactionType.INCOME:
            total_income += transaction.amount
    
    # Generate insights
    insights = []
    
    if total_income > 0:
        savings_rate = ((total_income - total_expense) / total_income) * 100
        if savings_rate < 10:
            insights.append("Tingkat tabungan Anda rendah. Pertimbangkan untuk mengurangi pengeluaran tidak penting.")
        elif savings_rate > 30:
            insights.append("Bagus! Tingkat tabungan Anda tinggi. Pertimbangkan untuk berinvestasi.")
    
    # Category-based insights
    if category_spending:
        # Find highest spending category
        highest_category = max(category_spending, key=category_spending.get)
        if category_spending[highest_category] > (total_expense * 0.3):
            insights.append(f"Pengeluaran Anda pada kategori {highest_category} sangat tinggi (lebih dari 30% dari total pengeluaran).")
    
    # Generic financial tips
    insights.extend([
        "Catat semua transaksi harian untuk mendapatkan gambaran yang akurat.",
        "Bangun dana darurat sebesar 3-6 kali pengeluaran bulanan Anda.",
        "Periksa pengeluaran bulanan untuk langganan yang tidak digunakan."
    ])
    
    return {"insights": insights}