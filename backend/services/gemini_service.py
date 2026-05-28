import asyncio
import json
import re
from typing import Optional

from config import GEMINI_API_KEY

try:
    import google.generativeai as genai
    _GENAI_AVAILABLE = True
except Exception:
    _GENAI_AVAILABLE = False


class GeminiUnavailable(Exception):
    pass


PRIMARY_MODEL = "gemini-2.0-flash"
FALLBACK_MODEL = "gemini-2.0-flash-lite"


class GeminiService:
    def __init__(self, api_key: str = GEMINI_API_KEY):
        self.api_key = api_key
        self.available = bool(api_key) and _GENAI_AVAILABLE
        if self.available:
            genai.configure(api_key=api_key)

    def _ensure(self):
        if not self.available:
            raise GeminiUnavailable("GEMINI_API_KEY not configured or google-generativeai not installed")

    async def _call(self, parts, model_name: str) -> str:
        loop = asyncio.get_event_loop()
        def sync():
            model = genai.GenerativeModel(model_name)
            resp = model.generate_content(parts)
            return resp.text or ""
        return await loop.run_in_executor(None, sync)

    async def _call_with_retry(self, parts) -> str:
        self._ensure()
        delays = [2, 4, 8]
        last_exc = None
        for i, delay in enumerate(delays):
            try:
                model = PRIMARY_MODEL if i < 2 else FALLBACK_MODEL
                return await self._call(parts, model)
            except Exception as e:
                last_exc = e
                await asyncio.sleep(delay)
        raise GeminiUnavailable(f"Gemini API failed after retries: {last_exc}")

    async def extract_transactions(self, page_images_png: list[bytes]) -> dict:
        self._ensure()
        prompt = (
            "Extract all transactions from this bank statement as a JSON object.\n"
            "Return ONLY valid JSON, no explanation, no markdown fences.\n"
            "Schema:\n"
            "{\n"
            '  "transactions": [\n'
            '    {"date":"YYYY-MM-DD","description":"string","debit":number_or_null,'
            '"credit":number_or_null,"balance":number_or_null}\n'
            "  ],\n"
            '  "opening_balance": number_or_null,\n'
            '  "closing_balance": number_or_null,\n'
            '  "statement_period_start": "YYYY-MM-DD" or null,\n'
            '  "statement_period_end": "YYYY-MM-DD" or null,\n'
            '  "account_holder_name": "string" or null,\n'
            '  "bank_name": "string" or null,\n'
            '  "currency": "string" or null\n'
            "}\n"
            "If a field is unknown, use null. Numbers must be raw numbers (no commas, no currency symbols)."
        )
        parts = [prompt]
        for img in page_images_png:
            parts.append({"mime_type": "image/png", "data": img})
        text = await self._call_with_retry(parts)
        return _parse_json_loose(text)

    async def analyze_ela_heatmap(self, ela_image: bytes) -> str:
        self._ensure()
        prompt = ("This is an Error Level Analysis heatmap of a bank statement page. "
                  "Identify any suspicious regions that suggest tampering. Be concise.")
        parts = [prompt, {"mime_type": "image/png", "data": ela_image}]
        return await self._call_with_retry(parts)

    async def analyze_transaction_descriptions(self, transactions: list[dict],
                                               claimed_bank: Optional[str]) -> dict:
        self._ensure()
        prompt = (
            f"Bank: {claimed_bank or 'unknown'}. Below are transaction descriptions. "
            "Return JSON: {\"consistent\": bool, \"anomalies\": [string], \"confidence\": 0-1}.\n"
            + json.dumps([t.get("description", "") for t in transactions])[:6000]
        )
        text = await self._call_with_retry([prompt])
        return _parse_json_loose(text)


def _parse_json_loose(text: str) -> dict:
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if m:
        text = m.group(1)
    else:
        m2 = re.search(r"\{.*\}", text, re.DOTALL)
        if m2:
            text = m2.group(0)
    try:
        return json.loads(text)
    except Exception as e:
        raise GeminiUnavailable(f"Could not parse Gemini JSON response: {e}")
