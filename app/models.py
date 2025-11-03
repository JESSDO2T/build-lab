from __future__ import annotations
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional
import re, hashlib

def normalize_legal_name(name: str) -> str:
    if not name:
        return ""
    s = name.strip()
    s = re.sub(r"\s+", " ", s)
    # 괄호/법적 접미어 제거 힌트 (확장 가능)
    s = re.sub(r"\b(Co\.?|Corp\.?|Ltd\.?|주식회사|(유)한회사)\b", "", s, flags=re.I)
    return s.strip()

def make_contractor_uid(legal_name: str, country: str = "KR") -> str:
    base = (normalize_legal_name(legal_name) + "|" + (country or "")).upper()
    h = hashlib.sha1(base.encode("utf-8")).hexdigest()[:12].upper()
    return f"CTR-{h}"

class Contractor(BaseModel):
    contractor_uid: str
    legal_name: str
    country: str = "KR"
    biz_reg_no: Optional[str] = None
    founded_year: Optional[int] = None
    hq_city: Optional[str] = None
    website: Optional[str] = None
    status: str = "active"

class CompanyAlias(BaseModel):
    contractor_uid: str
    alias: str
    source: str
    confidence: float = 0.9

class License(BaseModel):
    contractor_uid: str
    license_system: str
    license_type: str
    license_no: Optional[str] = None
    status: str = "valid"
    valid_from: Optional[str] = None
    valid_to: Optional[str] = None

class Patent(BaseModel):
    contractor_uid: str
    patent_no: str
    title: str
    ipc: Optional[str] = None
    filing_date: Optional[str] = None
    grant_date: Optional[str] = None
    assignee_raw: Optional[str] = None
    source: str

class Method(BaseModel):
    method_code: str
    method_name: str
    category: str
    ipc_hint: Optional[str] = None
    keywords: Optional[str] = None

class MethodCapability(BaseModel):
    contractor_uid: str
    method_code: str
    score_efficiency: Optional[float] = None
    score_quality: Optional[float] = None
    score_safety: Optional[float] = None
    evidence: Optional[str] = None

class Source(BaseModel):
    source_id: str
    name: str
    type: str
    base_url: str
    refresh_days: int = 7
