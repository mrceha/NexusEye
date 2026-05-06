# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Pydantic Schemas for API Request/Response
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field, field_validator
import re


# ══════════════════════════════════════════════════════════
#  Auth Schemas
# ══════════════════════════════════════════════════════════

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: UUID
    username: str
    email: str
    api_key: str
    is_active: bool
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ══════════════════════════════════════════════════════════
#  Scan Schemas
# ══════════════════════════════════════════════════════════

class ScanCreate(BaseModel):
    name: Optional[str] = None
    targets: str = Field(..., description="Comma-separated IP addresses or CIDR ranges")
    ports: Optional[str] = Field(None, description="Port ranges (e.g. '22,80,443' or '1-1024') or preset ('top100','top1000')")
    scan_type: str = Field("standard", description="quick, standard, deep, or custom")
    
    @field_validator("targets")
    @classmethod
    def validate_targets(cls, v):
        targets = [t.strip() for t in v.split(",")]
        ip_pattern = re.compile(
            r'^(\d{1,3}\.){3}\d{1,3}(/\d{1,2})?$'
        )
        for target in targets:
            if not ip_pattern.match(target):
                raise ValueError(f"Invalid target format: {target}")
        return v
    
    @field_validator("scan_type")
    @classmethod
    def validate_scan_type(cls, v):
        valid = {"quick", "standard", "deep", "custom"}
        if v not in valid:
            raise ValueError(f"scan_type must be one of: {valid}")
        return v


class ScanResponse(BaseModel):
    id: UUID
    user_id: UUID
    name: Optional[str]
    targets: str
    ports: Optional[str]
    scan_type: str
    status: str
    total_hosts: int
    scanned_hosts: int
    open_ports_found: int
    devices_found: int
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


class ScanProgress(BaseModel):
    scan_id: UUID
    status: str
    scanned_hosts: int
    total_hosts: int
    open_ports_found: int
    devices_found: int
    progress_percent: float
    current_target: Optional[str] = None


# ══════════════════════════════════════════════════════════
#  Device / Search Schemas
# ══════════════════════════════════════════════════════════

class PortInfo(BaseModel):
    port: int
    protocol: str = "tcp"
    state: str = "open"
    service: Optional[str] = None
    product: Optional[str] = None
    version: Optional[str] = None
    banner: Optional[str] = None
    cpe: Optional[str] = None


class GeoInfo(BaseModel):
    country: Optional[str] = None
    country_code: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    asn: Optional[int] = None
    isp: Optional[str] = None
    org: Optional[str] = None


class VulnInfo(BaseModel):
    cve_id: str
    severity: str  # critical, high, medium, low
    cvss_score: Optional[float] = None
    summary: Optional[str] = None
    references: list[str] = []


class DeviceDocument(BaseModel):
    """Elasticsearch document for an indexed device."""
    ip: str
    hostnames: list[str] = []
    ports: list[PortInfo] = []
    os: Optional[str] = None
    os_family: Optional[str] = None
    geo: Optional[GeoInfo] = None
    vulns: list[VulnInfo] = []
    tags: list[str] = []
    last_scan: Optional[datetime] = None
    scan_id: Optional[str] = None
    whois: Optional[dict] = None
    dns: Optional[dict] = None
    
    # Derived fields for search
    services: list[str] = []       # ["http", "ssh", "mysql"]
    products: list[str] = []       # ["Apache", "OpenSSH"]
    banners_text: Optional[str] = None  # Concatenated banners for full-text


class DeviceResponse(BaseModel):
    ip: str
    hostnames: list[str] = []
    ports: list[PortInfo] = []
    os: Optional[str] = None
    geo: Optional[GeoInfo] = None
    vulns: list[VulnInfo] = []
    tags: list[str] = []
    last_scan: Optional[datetime] = None
    services: list[str] = []
    products: list[str] = []


class SearchQuery(BaseModel):
    q: Optional[str] = None
    port: Optional[int] = None
    service: Optional[str] = None
    product: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    asn: Optional[int] = None
    os: Optional[str] = None
    has_vuln: Optional[bool] = None
    page: int = Field(1, ge=1)
    per_page: int = Field(20, ge=1, le=100)


class SearchResult(BaseModel):
    total: int
    page: int
    per_page: int
    pages: int
    results: list[DeviceResponse]
    aggregations: Optional[dict] = None


# ══════════════════════════════════════════════════════════
#  Stats Schemas
# ══════════════════════════════════════════════════════════

class StatsSummary(BaseModel):
    total_devices: int
    total_ports: int
    total_services: int
    total_vulns: int
    total_scans: int
    countries: int


class TopItem(BaseModel):
    name: str
    count: int
    percentage: float = 0.0


class StatsResponse(BaseModel):
    summary: StatsSummary
    top_ports: list[TopItem] = []
    top_services: list[TopItem] = []
    top_countries: list[TopItem] = []
    top_products: list[TopItem] = []
    top_vulns: list[TopItem] = []
