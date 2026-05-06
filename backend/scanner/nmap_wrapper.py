# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Nmap Wrapper
Subprocess integration for deep service enumeration.
"""
import asyncio
import json
import logging
import xml.etree.ElementTree as ET
from typing import Optional
from dataclasses import dataclass, field

from backend.config import get_settings

settings = get_settings()
logger = logging.getLogger("nexuseye.nmap")


@dataclass
class NmapPortResult:
    port: int
    protocol: str = "tcp"
    state: str = "open"
    service: Optional[str] = None
    product: Optional[str] = None
    version: Optional[str] = None
    extra_info: Optional[str] = None
    cpe: Optional[str] = None
    scripts: dict = field(default_factory=dict)


@dataclass
class NmapHostResult:
    ip: str
    hostname: Optional[str] = None
    os: Optional[str] = None
    os_accuracy: int = 0
    ports: list[NmapPortResult] = field(default_factory=list)
    uptime: Optional[str] = None
    mac: Optional[str] = None


class NmapWrapper:
    """Wraps nmap CLI for deep service enumeration."""

    def __init__(self, nmap_path: str = None):
        self.nmap_path = nmap_path or settings.NMAP_PATH

    async def check_available(self) -> bool:
        try:
            proc = await asyncio.create_subprocess_exec(
                self.nmap_path, "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await proc.communicate()
            return b"Nmap" in stdout
        except FileNotFoundError:
            return False

    async def scan(
        self, target: str, ports: list[int] = None,
        service_detection: bool = True, os_detection: bool = False,
        scripts: bool = False, timeout: int = 300,
    ) -> Optional[NmapHostResult]:
        """Run nmap scan and parse XML output."""
        args = [self.nmap_path, "-oX", "-"]  # XML to stdout

        if service_detection:
            args.append("-sV")
        if os_detection:
            args.append("-O")
        if scripts:
            args.append("-sC")

        if ports:
            port_str = ",".join(str(p) for p in ports[:1000])
            args.extend(["-p", port_str])

        args.extend(["--host-timeout", f"{timeout}s", "-T4", target])
        logger.info(f"Running nmap: {' '.join(args)}")

        try:
            proc = await asyncio.create_subprocess_exec(
                *args,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=timeout + 30
            )

            if proc.returncode != 0:
                logger.error(f"Nmap failed: {stderr.decode()}")
                return None

            return self._parse_xml(stdout.decode(), target)
        except asyncio.TimeoutError:
            logger.error(f"Nmap timed out for {target}")
            proc.kill()
            return None
        except Exception as e:
            logger.error(f"Nmap error: {e}")
            return None

    def _parse_xml(self, xml_str: str, target: str) -> Optional[NmapHostResult]:
        """Parse nmap XML output."""
        try:
            root = ET.fromstring(xml_str)
        except ET.ParseError as e:
            logger.error(f"XML parse error: {e}")
            return None

        host_el = root.find(".//host")
        if host_el is None:
            return None

        result = NmapHostResult(ip=target)

        # Hostname
        hostname_el = host_el.find(".//hostname")
        if hostname_el is not None:
            result.hostname = hostname_el.get("name")

        # OS detection
        osmatch = host_el.find(".//osmatch")
        if osmatch is not None:
            result.os = osmatch.get("name")
            try:
                result.os_accuracy = int(osmatch.get("accuracy", 0))
            except ValueError:
                pass

        # Ports
        for port_el in host_el.findall(".//port"):
            state_el = port_el.find("state")
            if state_el is None or state_el.get("state") != "open":
                continue

            svc = port_el.find("service")
            port_result = NmapPortResult(
                port=int(port_el.get("portid", 0)),
                protocol=port_el.get("protocol", "tcp"),
                state="open",
            )

            if svc is not None:
                port_result.service = svc.get("name")
                port_result.product = svc.get("product")
                port_result.version = svc.get("version")
                port_result.extra_info = svc.get("extrainfo")
                cpe_el = svc.find("cpe")
                if cpe_el is not None:
                    port_result.cpe = cpe_el.text

            # NSE scripts
            for script_el in port_el.findall("script"):
                sid = script_el.get("id")
                sout = script_el.get("output")
                if sid and sout:
                    port_result.scripts[sid] = sout

            result.ports.append(port_result)

        return result
