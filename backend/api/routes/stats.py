# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Statistics API Routes
"""
from fastapi import APIRouter, Depends

from backend.models.elastic import es_client, get_device_count
from backend.models.schemas import StatsResponse, StatsSummary, TopItem
from backend.api.routes.auth import get_current_user
from backend.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/stats", tags=["Statistics"])


@router.get("", response_model=StatsResponse)
async def get_stats(_user=Depends(get_current_user)):
    """Get global statistics and aggregations."""
    try:
        total_devices = await get_device_count()

        agg_body = {
            "size": 0,
            "aggs": {
                "total_ports": {"nested": {"path": "ports"}, "aggs": {"count": {"value_count": {"field": "ports.port"}}}},
                "unique_services": {"cardinality": {"field": "services"}},
                "total_vulns": {"nested": {"path": "vulns"}, "aggs": {"count": {"value_count": {"field": "vulns.cve_id"}}}},
                "unique_countries": {"cardinality": {"field": "geo.country_code"}},
                "top_ports": {"nested": {"path": "ports"}, "aggs": {"ports": {"terms": {"field": "ports.port", "size": 15}}}},
                "top_services": {"terms": {"field": "services", "size": 15}},
                "top_countries": {"terms": {"field": "geo.country_code", "size": 15}},
                "top_products": {"terms": {"field": "products", "size": 15}},
                "top_vulns": {"nested": {"path": "vulns"}, "aggs": {"vulns": {"terms": {"field": "vulns.cve_id", "size": 10}}}},
            },
        }

        result = await es_client.search(index=settings.ES_INDEX_DEVICES, body=agg_body)
        aggs = result.get("aggregations", {})

        total_ports = aggs.get("total_ports", {}).get("count", {}).get("value", 0)
        unique_services = aggs.get("unique_services", {}).get("value", 0)
        total_vulns = aggs.get("total_vulns", {}).get("count", {}).get("value", 0)
        countries = aggs.get("unique_countries", {}).get("value", 0)

        def _parse_buckets(key, nested_key=None):
            data = aggs.get(key, {})
            if nested_key:
                data = data.get(nested_key, {})
            buckets = data.get("buckets", [])
            total = sum(b["doc_count"] for b in buckets) or 1
            return [TopItem(name=str(b["key"]), count=b["doc_count"], percentage=round(b["doc_count"] / total * 100, 1)) for b in buckets]

        return StatsResponse(
            summary=StatsSummary(
                total_devices=total_devices, total_ports=total_ports,
                total_services=unique_services, total_vulns=total_vulns,
                total_scans=0, countries=countries,
            ),
            top_ports=_parse_buckets("top_ports", "ports"),
            top_services=_parse_buckets("top_services"),
            top_countries=_parse_buckets("top_countries"),
            top_products=_parse_buckets("top_products"),
            top_vulns=_parse_buckets("top_vulns", "vulns"),
        )
    except Exception as e:
        return StatsResponse(
            summary=StatsSummary(total_devices=0, total_ports=0, total_services=0, total_vulns=0, total_scans=0, countries=0),
        )


@router.get("/geo")
async def get_geo_data(_user=Depends(get_current_user)):
    """Get all device locations for map visualization."""
    try:
        result = await es_client.search(
            index=settings.ES_INDEX_DEVICES,
            body={
                "query": {"exists": {"field": "geo.location"}},
                "size": 5000,
                "_source": ["ip", "geo.location", "geo.country_code", "geo.city", "services", "ports.port"],
            },
        )
        points = []
        for hit in result["hits"]["hits"]:
            src = hit["_source"]
            geo = src.get("geo", {})
            loc = geo.get("location")
            if loc:
                points.append({
                    "ip": src.get("ip"),
                    "lat": loc.get("lat"),
                    "lon": loc.get("lon"),
                    "country": geo.get("country_code"),
                    "city": geo.get("city"),
                    "services": src.get("services", [])[:3],
                })
        return {"points": points, "total": len(points)}
    except Exception:
        return {"points": [], "total": 0}
