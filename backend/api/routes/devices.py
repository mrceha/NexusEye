# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Device Detail API Routes
"""
from fastapi import APIRouter, Depends, HTTPException

from backend.models.elastic import get_device_by_ip, es_client
from backend.models.schemas import DeviceResponse, PortInfo, GeoInfo, VulnInfo
from backend.api.routes.auth import get_current_user
from backend.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/devices", tags=["Devices"])


def _parse_device(src: dict) -> DeviceResponse:
    """Parse ES source into DeviceResponse."""
    ports = [PortInfo(**p) for p in src.get("ports", [])]
    geo_data = src.get("geo")
    geo = None
    if geo_data:
        geo_data = dict(geo_data)
        loc = geo_data.pop("location", None)
        if loc:
            geo_data["latitude"] = loc.get("lat")
            geo_data["longitude"] = loc.get("lon")
        geo = GeoInfo(**geo_data)
    vulns = [VulnInfo(**v) for v in src.get("vulns", [])]
    return DeviceResponse(
        ip=src.get("ip", ""), hostnames=src.get("hostnames", []),
        ports=ports, os=src.get("os"), geo=geo, vulns=vulns,
        tags=src.get("tags", []), last_scan=src.get("last_scan"),
        services=src.get("services", []), products=src.get("products", []),
    )


@router.get("/{ip}", response_model=DeviceResponse)
async def get_device(ip: str, _user=Depends(get_current_user)):
    """Get full device profile by IP."""
    device = await get_device_by_ip(ip)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return _parse_device(device)


@router.get("/{ip}/history")
async def get_device_history(ip: str, _user=Depends(get_current_user)):
    """Get scan history for a device (placeholder — requires time-series index)."""
    device = await get_device_by_ip(ip)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return {
        "ip": ip,
        "scans": [{"scan_id": device.get("scan_id"), "timestamp": device.get("last_scan"), "ports_open": len(device.get("ports", []))}],
    }


@router.get("")
async def list_devices(
    page: int = 1, per_page: int = 20,
    _user=Depends(get_current_user),
):
    """List all indexed devices."""
    from_ = (page - 1) * per_page
    try:
        result = await es_client.search(
            index=settings.ES_INDEX_DEVICES,
            body={"query": {"match_all": {}}, "from": from_, "size": per_page, "sort": [{"last_scan": {"order": "desc"}}]},
        )
        total = result["hits"]["total"]["value"] if isinstance(result["hits"]["total"], dict) else result["hits"]["total"]
        devices = [_parse_device(hit["_source"]) for hit in result["hits"]["hits"]]
        return {"total": total, "page": page, "per_page": per_page, "results": devices}
    except Exception:
        return {"total": 0, "page": page, "per_page": per_page, "results": []}
