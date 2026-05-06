# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Elasticsearch Index Mappings & Client
"""
from elasticsearch import AsyncElasticsearch
from backend.config import get_settings

settings = get_settings()

# ── Elasticsearch Client ─────────────────────────────────
es_client = AsyncElasticsearch(
    hosts=[settings.ES_URL],
    request_timeout=30,
    max_retries=3,
    retry_on_timeout=True,
)


# ── Device Index Mapping ─────────────────────────────────
DEVICE_MAPPING = {
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
        "analysis": {
            "analyzer": {
                "banner_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": ["lowercase", "stop"]
                }
            }
        }
    },
    "mappings": {
        "properties": {
            "ip": {"type": "ip"},
            "hostnames": {"type": "keyword"},
            "ports": {
                "type": "nested",
                "properties": {
                    "port": {"type": "integer"},
                    "protocol": {"type": "keyword"},
                    "state": {"type": "keyword"},
                    "service": {"type": "keyword"},
                    "product": {"type": "keyword"},
                    "version": {"type": "keyword"},
                    "banner": {
                        "type": "text",
                        "analyzer": "banner_analyzer",
                        "fields": {
                            "raw": {"type": "keyword", "ignore_above": 8192}
                        }
                    },
                    "cpe": {"type": "keyword"},
                }
            },
            "os": {"type": "keyword"},
            "os_family": {"type": "keyword"},
            "geo": {
                "properties": {
                    "country": {"type": "keyword"},
                    "country_code": {"type": "keyword"},
                    "city": {"type": "keyword"},
                    "location": {"type": "geo_point"},
                    "asn": {"type": "integer"},
                    "isp": {"type": "keyword"},
                    "org": {"type": "keyword"},
                }
            },
            "vulns": {
                "type": "nested",
                "properties": {
                    "cve_id": {"type": "keyword"},
                    "severity": {"type": "keyword"},
                    "cvss_score": {"type": "float"},
                    "summary": {"type": "text"},
                }
            },
            "tags": {"type": "keyword"},
            "services": {"type": "keyword"},
            "products": {"type": "keyword"},
            "banners_text": {
                "type": "text",
                "analyzer": "banner_analyzer"
            },
            "last_scan": {"type": "date"},
            "scan_id": {"type": "keyword"},
            "whois": {"type": "object", "enabled": False},
            "dns": {"type": "object", "enabled": False},
        }
    }
}


async def init_elasticsearch():
    """Create indices if they don't exist."""
    index_name = settings.ES_INDEX_DEVICES
    exists = await es_client.indices.exists(index=index_name)
    if not exists:
        await es_client.indices.create(index=index_name, body=DEVICE_MAPPING)
        print(f"[ES] Created index: {index_name}")
    else:
        print(f"[ES] Index already exists: {index_name}")


async def close_elasticsearch():
    """Close ES client."""
    await es_client.close()


async def index_device(device_data: dict):
    """Index or update a device document."""
    ip = device_data.get("ip")
    if not ip:
        return
    
    # Convert geo lat/lon to geo_point format
    geo = device_data.get("geo")
    if geo and geo.get("latitude") and geo.get("longitude"):
        geo["location"] = {
            "lat": geo.pop("latitude"),
            "lon": geo.pop("longitude"),
        }
    
    await es_client.index(
        index=settings.ES_INDEX_DEVICES,
        id=ip,  # Use IP as document ID (upsert behavior)
        document=device_data,
    )


async def search_devices(query: dict, page: int = 1, per_page: int = 20):
    """Search devices with ES query DSL."""
    from_ = (page - 1) * per_page
    
    result = await es_client.search(
        index=settings.ES_INDEX_DEVICES,
        body=query,
        from_=from_,
        size=per_page,
    )
    
    return result


async def get_device_by_ip(ip: str) -> dict | None:
    """Get a single device by IP."""
    try:
        result = await es_client.get(
            index=settings.ES_INDEX_DEVICES,
            id=ip,
        )
        return result["_source"]
    except Exception:
        return None


async def get_aggregations(agg_query: dict) -> dict:
    """Run aggregation queries."""
    result = await es_client.search(
        index=settings.ES_INDEX_DEVICES,
        body=agg_query,
        size=0,
    )
    return result.get("aggregations", {})


async def delete_device(ip: str):
    """Delete a device document."""
    try:
        await es_client.delete(
            index=settings.ES_INDEX_DEVICES,
            id=ip,
        )
    except Exception:
        pass


async def get_device_count() -> int:
    """Get total device count."""
    try:
        result = await es_client.count(index=settings.ES_INDEX_DEVICES)
        return result["count"]
    except Exception:
        return 0
