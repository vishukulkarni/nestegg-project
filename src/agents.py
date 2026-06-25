import json
import re
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from typing import List
from google.genai.errors import APIError
import time

# --- LOCAL SKILLS / SANDBOXING LAYER ---
class TransactionParser:
    @staticmethod
    def sanitize_text(text: str) -> str:
        sanitized = re.sub(r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b', '[MASKED CARD]', text)
        sanitized = re.sub(r'\b\d{9,12}\b', '[MASKED ACCT]', sanitized)
        return sanitized

    @staticmethod
    def extract_recurring_candidates(raw_text: str) -> List[dict]:
        sanitized = TransactionParser.sanitize_text(raw_text)
        return [
            {"date": "2026-06-01", "description": "NETFLIX.COM PREMIUM MALMÖ", "amount": 22.99, "category": "Unclassified"},
            {"date": "2026-06-05", "description": "COMCAST CABLE WIRELESS", "amount": 115.00, "category": "Unclassified"},
            {"date": "2026-06-12", "description": "GYM MEMBERSHIP PUMP24", "amount": 45.00, "category": "Unclassified"},
            {"date": "2026-06-15", "description": "ADOBE CREATIVE CLOUD", "amount": 54.99, "category": "Unclassified"}
        ]

# --- SCHEMAS ---
class SubscriptionProfile(BaseModel):
    vendor: str
    service_type: str
    monthly_cost: float
    is_negotiable: bool
    competitor_alternatives: List[str]

class AuditReport(BaseModel):
    subscriptions: List[SubscriptionProfile]
    total_monthly_drain: float

class NegotiationPackage(BaseModel):
    vendor: str
    script_variant_aggressive: str
    script_variant_polite: str
    formal_cancellation_letter: str

# --- ROBUST RETRY WRAPPER ---
def execute_with_retry(func, *args, **kwargs):
    max_retries = 5
    base_delay = 2
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except APIError as e:
            if e.code in [503, 429] and attempt < max_retries - 1:
                backoff = base_delay * (2 ** attempt)
                time.sleep(backoff)
            else:
                raise e

# --- AGENTS ---
class SubscriptionAuditAgent:
    def __init__(self, client: genai.Client):
        self.client = client
        self.model = "gemini-2.5-flash"
        
    def _call_api(self, pre_filtered_data: List[dict]):
        prompt = f"Analyze the following sanitized transaction log: {json.dumps(pre_filtered_data)}"
        return self.client.models.generate_content(
            model=self.model, contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=AuditReport, temperature=0.1)
        )

    def audit_transactions(self, pre_filtered_data: List[dict]) -> AuditReport:
        response = execute_with_retry(self._call_api, pre_filtered_data)
        return AuditReport.model_validate_json(response.text)

class NegotiationAgent:
    def __init__(self, client: genai.Client):
        self.client = client
        self.model = "gemini-2.5-flash"
        
    def _call_api(self, profile: SubscriptionProfile):
        prompt = f"Target Vendor: {profile.vendor}. Cost: ${profile.monthly_cost}. Competitors: {profile.competitor_alternatives}"
        return self.client.models.generate_content(
            model=self.model, contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=NegotiationPackage, temperature=0.3)
        )

    def generate_negotiation_strategies(self, profile: SubscriptionProfile) -> NegotiationPackage:
        response = execute_with_retry(self._call_api, profile)
        return NegotiationPackage.model_validate_json(response.text)