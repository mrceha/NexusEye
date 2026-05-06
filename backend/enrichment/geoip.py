# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — GeoIP Lookup
Uses MaxMind GeoLite2 database for IP geolocation.
"""
import logging
from typing import Optional

from backend.config import get_settings

settings = get_settings()
logger = logging.getLogger("nexuseye.geoip")

try:
    import geoip2.database
    HAS_GEOIP = True
except ImportError:
    HAS_GEOIP = False
    logger.warning("geoip2 not installed — GeoIP lookups disabled")


class GeoIPLookup:
    """IP geolocation using MaxMind GeoLite2."""

    def __init__(self):
        self._city_reader = None
        self._asn_reader = None
        self._init_readers()

    def _init_readers(self):
        if not HAS_GEOIP:
            return
        try:
            self._city_reader = geoip2.database.Reader(settings.GEOIP_DB_PATH)
            logger.info("GeoIP City database loaded")
        except Exception as e:
            logger.warning(f"Could not load GeoIP City DB: {e}")
        try:
            self._asn_reader = geoip2.database.Reader(settings.GEOIP_ASN_PATH)
            logger.info("GeoIP ASN database loaded")
        except Exception as e:
            logger.warning(f"Could not load GeoIP ASN DB: {e}")

    def lookup(self, ip: str) -> Optional[dict]:
        """Look up geolocation for an IP address."""
        result = {}

        if self._city_reader:
            try:
                resp = self._city_reader.city(ip)
                result.update({
                    "country": resp.country.name,
                    "country_code": resp.country.iso_code,
                    "city": resp.city.name if resp.city else None,
                    "latitude": resp.location.latitude if resp.location else None,
                    "longitude": resp.location.longitude if resp.location else None,
                })
            except Exception:
                pass

        if self._asn_reader:
            try:
                resp = self._asn_reader.asn(ip)
                result.update({
                    "asn": resp.autonomous_system_number,
                    "isp": resp.autonomous_system_organization,
                    "org": resp.autonomous_system_organization,
                })
            except Exception:
                pass

        return result if result else None

    def close(self):
        if self._city_reader:
            self._city_reader.close()
        if self._asn_reader:
            self._asn_reader.close()
