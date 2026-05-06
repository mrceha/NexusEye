# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Core Scan Engine Orchestrator
Coordinates port scanning, banner grabbing, service detection, and enrichment.
"""
import asyncio
import ipaddress
import logging
from datetime import datetime
from typing import Optional, Callable

from backend.scanner.port_scanner import AsyncPortScanner
from backend.scanner.banner_grabber import BannerGrabber
from backend.scanner.service_detector import detect_service, detect_os_from_banner
from backend.scanner.nmap_wrapper import NmapWrapper
from backend.scanner.masscan_wrapper import MasscanWrapper
from backend.scanner.probes import get_ports_for_scan_type
from backend.enrichment.geoip import GeoIPLookup
from backend.enrichment.dns_resolver import reverse_dns_lookup
from backend.enrichment.cve_matcher import CVEMatcher
from backend.models.schemas import DeviceDocument, PortInfo, GeoInfo, VulnInfo
from backend.models.elastic import index_device
from backend.config import get_settings

settings = get_settings()
logger = logging.getLogger("nexuseye.engine")


class ScanEngine:
    """Orchestrates the full scan pipeline."""

    def __init__(self):
        self.port_scanner = AsyncPortScanner()
        self.banner_grabber = BannerGrabber()
        self.nmap = NmapWrapper()
        self.masscan = MasscanWrapper()
        self.geoip = GeoIPLookup()
        self.cve_matcher = CVEMatcher()

    async def run_scan(
        self, targets: str, ports: str = None, scan_type: str = "standard",
        use_nmap: bool = True, progress_callback: Optional[Callable] = None,
        scan_id: str = None,
    ) -> list[DeviceDocument]:
        """Execute full scan pipeline."""
        # Parse targets into IP list
        ip_list = self._parse_targets(targets)
        port_list = get_ports_for_scan_type(scan_type, ports)

        logger.info(f"Scan {scan_id}: {len(ip_list)} hosts, {len(port_list)} ports, type={scan_type}")
        devices = []

        for idx, ip in enumerate(ip_list):
            try:
                device = await self._scan_single_host(ip, port_list, use_nmap, scan_id)
                if device:
                    devices.append(device)
                    # Index to Elasticsearch
                    await index_device(device.model_dump())
            except Exception as e:
                logger.error(f"Error scanning {ip}: {e}")

            if progress_callback:
                await progress_callback(
                    scanned=idx + 1, total=len(ip_list),
                    current_ip=ip, devices_found=len(devices),
                )

        logger.info(f"Scan {scan_id} complete: {len(devices)} devices found")
        return devices

    async def _scan_single_host(
        self, ip: str, ports: list[int], use_nmap: bool, scan_id: str
    ) -> Optional[DeviceDocument]:
        """Full pipeline for a single host."""
        # Phase 1: Port scan
        open_ports = await self.port_scanner.scan_host(ip, ports)
        if not open_ports:
            return None

        open_port_numbers = [r.port for r in open_ports]
        logger.info(f"{ip}: {len(open_port_numbers)} open ports: {open_port_numbers[:20]}")

        # Phase 2: Banner grab
        banners = await self.banner_grabber.grab_multiple(ip, open_port_numbers)
        banner_map = {b.port: b for b in banners}

        # Phase 3: Nmap deep scan (optional)
        nmap_data = {}
        if use_nmap and len(open_port_numbers) <= 100:
            nmap_available = await self.nmap.check_available()
            if nmap_available:
                nmap_result = await self.nmap.scan(ip, open_port_numbers)
                if nmap_result:
                    nmap_data = {p.port: p for p in nmap_result.ports}

        # Phase 4: Build port info
        port_infos = []
        all_services = set()
        all_products = set()
        all_banners = []
        detected_os = None

        for port_result in open_ports:
            port_num = port_result.port
            banner_result = banner_map.get(port_num)
            nmap_port = nmap_data.get(port_num)
            banner_text = ""

            if banner_result:
                banner_text = banner_result.banner
            elif port_result.banner:
                banner_text = port_result.banner

            # Service detection
            if nmap_port and nmap_port.service:
                svc = nmap_port.service
                product = nmap_port.product
                version = nmap_port.version
                cpe = nmap_port.cpe
            else:
                detected = detect_service(banner_text, port_num)
                svc = detected.service
                product = detected.product
                version = detected.version
                cpe = detected.cpe

            if svc:
                all_services.add(svc)
            if product:
                all_products.add(product)
            if banner_text:
                all_banners.append(banner_text)
                os_hint = detect_os_from_banner(banner_text)
                if os_hint and not detected_os:
                    detected_os = os_hint

            port_infos.append(PortInfo(
                port=port_num, protocol="tcp", state="open",
                service=svc, product=product, version=version,
                banner=banner_text[:4096] if banner_text else None, cpe=cpe,
            ))

        # Phase 5: Enrichment
        geo_info = self.geoip.lookup(ip)
        hostnames = await reverse_dns_lookup(ip)
        vulns = self.cve_matcher.match_services(port_infos)

        # Use nmap OS detection if available
        if nmap_data and hasattr(list(nmap_data.values())[0], 'os') if nmap_data else False:
            pass  # Already set above

        geo = None
        if geo_info:
            geo = GeoInfo(
                country=geo_info.get("country"),
                country_code=geo_info.get("country_code"),
                city=geo_info.get("city"),
                latitude=geo_info.get("latitude"),
                longitude=geo_info.get("longitude"),
                asn=geo_info.get("asn"),
                isp=geo_info.get("isp"),
                org=geo_info.get("org"),
            )

        return DeviceDocument(
            ip=ip,
            hostnames=hostnames,
            ports=port_infos,
            os=detected_os,
            geo=geo,
            vulns=[VulnInfo(**v) for v in vulns] if vulns else [],
            services=list(all_services),
            products=list(all_products),
            banners_text="\n---\n".join(all_banners[:10]),
            last_scan=datetime.utcnow(),
            scan_id=scan_id,
        )

    @staticmethod
    def _parse_targets(targets: str) -> list[str]:
        """Parse target string into list of IPs."""
        ip_list = []
        for target in targets.split(","):
            target = target.strip()
            if "/" in target:
                try:
                    network = ipaddress.ip_network(target, strict=False)
                    for ip in network.hosts():
                        ip_list.append(str(ip))
                        if len(ip_list) >= settings.SCAN_MAX_TARGETS:
                            break
                except ValueError:
                    continue
            else:
                try:
                    ipaddress.ip_address(target)
                    ip_list.append(target)
                except ValueError:
                    continue
        return ip_list[:settings.SCAN_MAX_TARGETS]
