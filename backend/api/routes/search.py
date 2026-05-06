# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Search API Routes
Shodan-style query language with Elasticsearch backend.
"""
from fastapi import APIRouter, Depends, Query
from typing import Optional

from backend.models.elastic import es_client
from backend.models.schemas import SearchResult, DeviceResponse, PortInfo, GeoInfo, VulnInfo
from backend.api.routes.auth import get_current_user
from backend.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/search", tags=["Search"])


def build_es_query(
    q: str = None, port: int = None, service: str = None,
    product: str = None, country: str = None, city: str = None,
    asn: int = None, os: str = None, has_vuln: bool = None,
) -> dict:
    """Build Elasticsearch query from Shodan-style filters."""
    must = []
    filters = []

    # Full-text query
    if q:
        # Parse Shodan-style query: "apache country:US port:80"
        parts = q.split()
        text_parts = []
        for part in parts:
            if ":" in part:
                key, val = part.split(":", 1)
                key = key.lower()
                if key == "port":
                    try:
                        filters.append({"nested": {"path": "ports", "query": {"term": {"ports.port": int(val)}}}})
                    except ValueError:
                        pass
                elif key == "country":
                    filters.append({"term": {"geo.country_code": val.upper()}})
                elif key == "city":
                    filters.append({"term": {"geo.city": val}})
                elif key == "service":
                    filters.append({"term": {"services": val.lower()}})
                elif key == "product":
                    filters.append({"term": {"products": val}})
                elif key == "os":
                    filters.append({"term": {"os": val}})
                elif key == "asn":
                    try:
                        filters.append({"term": {"geo.asn": int(val)}})
                    except ValueError:
                        pass
                elif key == "org":
                    filters.append({"term": {"geo.org": val}})
                elif key == "hostname":
                    filters.append({"term": {"hostnames": val}})
                elif key == "net":
                    filters.append({"term": {"ip": val}})
                else:
                    text_parts.append(part)
            else:
                text_parts.append(part)

        if text_parts:
            search_text = " ".join(text_parts)
            must.append({
                "multi_match": {
                    "query": search_text,
                    "fields": ["banners_text", "hostnames", "products", "services", "os"],
                    "type": "best_fields",
                    "fuzziness": "AUTO",
                }
            })

    # Explicit filters
    if port:
        filters.append({"nested": {"path": "ports", "query": {"term": {"ports.port": port}}}})
    if service:
        filters.append({"term": {"services": service.lower()}})
    if product:
        filters.append({"term": {"products": product}})
    if country:
        filters.append({"term": {"geo.country_code": country.upper()}})
    if city:
        filters.append({"term": {"geo.city": city}})
    if asn:
        filters.append({"term": {"geo.asn": asn}})
    if os:
        filters.append({"term": {"os": os}})
    if has_vuln:
        filters.append({"nested": {"path": "vulns", "query": {"exists": {"field": "vulns.cve_id"}}}})

    query = {"bool": {}}
    if must:
        query["bool"]["must"] = must
    if filters:
        query["bool"]["filter"] = filters
    if not must and not filters:
        query = {"match_all": {}}

    return query


@router.get("", response_model=SearchResult)
async def search_devices(
    q: Optional[str] = Query(None, description="Search query (Shodan-style)"),
    port: Optional[int] = Query(None),
    service: Optional[str] = Query(None),
    product: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    asn: Optional[int] = Query(None),
    os: Optional[str] = Query(None),
    has_vuln: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    _user=Depends(get_current_user),
):
    """Search indexed devices with Shodan-style query syntax."""
    es_query = build_es_query(q, port, service, product, country, city, asn, os, has_vuln)
    from_ = (page - 1) * per_page

    body = {
        "query": es_query,
        "from": from_,
        "size": per_page,
        "sort": [{"last_scan": {"order": "desc"}}],
        "aggs": {
            "top_ports": {"nested": {"path": "ports"}, "aggs": {"ports": {"terms": {"field": "ports.port", "size": 10}}}},
            "top_services": {"terms": {"field": "services", "size": 10}},
            "top_countries": {"terms": {"field": "geo.country_code", "size": 10}},
            "top_products": {"terms": {"field": "products", "size": 10}},
        },
    }

    try:
        result = await es_client.search(index=settings.ES_INDEX_DEVICES, body=body)
    except Exception:
        return SearchResult(total=0, page=page, per_page=per_page, pages=0, results=[])

    total = result["hits"]["total"]["value"] if isinstance(result["hits"]["total"], dict) else result["hits"]["total"]
    pages = (total + per_page - 1) // per_page

    devices = []
    for hit in result["hits"]["hits"]:
        src = hit["_source"]
        ports = [PortInfo(**p) for p in src.get("ports", [])]
        geo_data = src.get("geo")
        geo = None
        if geo_data:
            loc = geo_data.pop("location", None)
            if loc:
                geo_data["latitude"] = loc.get("lat")
                geo_data["longitude"] = loc.get("lon")
            geo = GeoInfo(**geo_data)
        vulns = [VulnInfo(**v) for v in src.get("vulns", [])]
        devices.append(DeviceResponse(
            ip=src.get("ip", ""), hostnames=src.get("hostnames", []),
            ports=ports, os=src.get("os"), geo=geo, vulns=vulns,
            tags=src.get("tags", []), last_scan=src.get("last_scan"),
            services=src.get("services", []), products=src.get("products", []),
        ))

    # Parse aggregations
    aggs = {}
    raw_aggs = result.get("aggregations", {})
    for key in ["top_services", "top_countries", "top_products"]:
        if key in raw_aggs:
            aggs[key] = [{"name": b["key"], "count": b["doc_count"]} for b in raw_aggs[key].get("buckets", [])]
    if "top_ports" in raw_aggs:
        aggs["top_ports"] = [{"name": str(b["key"]), "count": b["doc_count"]} for b in raw_aggs["top_ports"].get("ports", {}).get("buckets", [])]

    return SearchResult(total=total, page=page, per_page=per_page, pages=pages, results=devices, aggregations=aggs)
