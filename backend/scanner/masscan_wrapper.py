# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Masscan Wrapper
High-speed port discovery using masscan subprocess.
"""
import asyncio
import json
import logging
from typing import Optional
from dataclasses import dataclass, field

from backend.config import get_settings

settings = get_settings()
logger = logging.getLogger("nexuseye.masscan")


@dataclass
class MasscanResult:
    ip: str
    ports: list[int] = field(default_factory=list)


class MasscanWrapper:
    """Wraps masscan CLI for ultra-fast port discovery."""

    def __init__(self, masscan_path: str = None, rate: int = None):
        self.masscan_path = masscan_path or settings.MASSCAN_PATH
        self.rate = rate or settings.SCAN_RATE_LIMIT

    async def check_available(self) -> bool:
        try:
            proc = await asyncio.create_subprocess_exec(
                self.masscan_path, "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await proc.communicate()
            return b"masscan" in stdout.lower() or b"Masscan" in stdout
        except FileNotFoundError:
            return False

    async def scan(
        self, target: str, ports: list[int] = None,
        rate: int = None, timeout: int = 600,
    ) -> list[MasscanResult]:
        """Run masscan and return discovered hosts/ports."""
        args = [self.masscan_path, target, "-oJ", "-", "--rate", str(rate or self.rate)]

        if ports:
            port_str = ",".join(str(p) for p in ports)
            args.extend(["-p", port_str])
        else:
            args.extend(["-p", "1-65535"])

        logger.info(f"Running masscan: {' '.join(args)}")

        try:
            proc = await asyncio.create_subprocess_exec(
                *args,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=timeout
            )

            if proc.returncode not in (0, 1):  # masscan returns 1 on some configs
                logger.error(f"Masscan failed: {stderr.decode()}")
                return []

            return self._parse_json(stdout.decode())
        except asyncio.TimeoutError:
            logger.error("Masscan timed out")
            proc.kill()
            return []
        except Exception as e:
            logger.error(f"Masscan error: {e}")
            return []

    def _parse_json(self, output: str) -> list[MasscanResult]:
        """Parse masscan JSON output."""
        results_map: dict[str, MasscanResult] = {}
        for line in output.strip().split("\n"):
            line = line.strip().rstrip(",")
            if not line or line in ("[", "]"):
                continue
            try:
                entry = json.loads(line)
                ip = entry.get("ip")
                if not ip:
                    continue
                if ip not in results_map:
                    results_map[ip] = MasscanResult(ip=ip)
                for port_info in entry.get("ports", []):
                    port = port_info.get("port")
                    if port and port not in results_map[ip].ports:
                        results_map[ip].ports.append(port)
            except json.JSONDecodeError:
                continue
        return list(results_map.values())
