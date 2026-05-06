# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Banner Grabber
Protocol-aware banner collection with active probing and TLS support.
"""
import asyncio
import ssl
import logging
from dataclasses import dataclass
from typing import Optional
from backend.scanner.probes import get_probe_for_port

logger = logging.getLogger("nexuseye.banner")


@dataclass
class BannerResult:
    ip: str
    port: int
    banner: str
    service_hint: str = "unknown"
    is_ssl: bool = False
    ssl_cert: Optional[dict] = None
    headers: Optional[dict] = None


class BannerGrabber:
    def __init__(self, timeout: float = 5.0, concurrency: int = 100):
        self.timeout = timeout
        self.semaphore = asyncio.Semaphore(concurrency)

    async def grab(self, ip: str, port: int) -> Optional[BannerResult]:
        async with self.semaphore:
            probe_data, is_ssl, service_hint = get_probe_for_port(port, ip)
            try:
                if is_ssl:
                    return await self._grab_ssl(ip, port, probe_data, service_hint)
                else:
                    return await self._grab_plain(ip, port, probe_data, service_hint)
            except Exception as e:
                logger.debug(f"Banner grab failed {ip}:{port} — {e}")
                return None

    async def _grab_plain(self, ip, port, probe, service_hint):
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port), timeout=self.timeout
            )
        except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
            return None
        banner = ""
        try:
            try:
                data = await asyncio.wait_for(reader.read(4096), timeout=3.0)
                if data:
                    banner = data.decode("utf-8", errors="replace").strip()
            except asyncio.TimeoutError:
                pass
            if not banner and probe:
                writer.write(probe)
                await writer.drain()
                try:
                    data = await asyncio.wait_for(reader.read(8192), timeout=3.0)
                    if data:
                        banner = data.decode("utf-8", errors="replace").strip()
                except asyncio.TimeoutError:
                    pass
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
        if banner:
            headers = self._parse_http_headers(banner) if banner.startswith("HTTP/") else None
            return BannerResult(ip=ip, port=port, banner=banner, service_hint=service_hint, headers=headers)
        return None

    async def _grab_ssl(self, ip, port, probe, service_hint):
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port, ssl=ctx), timeout=self.timeout
            )
        except (asyncio.TimeoutError, ConnectionRefusedError, OSError, ssl.SSLError):
            return None
        banner = ""
        ssl_cert = None
        try:
            ssl_obj = writer.get_extra_info("ssl_object")
            if ssl_obj:
                try:
                    cert = ssl_obj.getpeercert(binary_form=False)
                    if cert:
                        ssl_cert = {
                            "subject": dict(x[0] for x in cert.get("subject", ())),
                            "issuer": dict(x[0] for x in cert.get("issuer", ())),
                            "notBefore": cert.get("notBefore"),
                            "notAfter": cert.get("notAfter"),
                        }
                except Exception:
                    pass
            if probe:
                writer.write(probe)
                await writer.drain()
            try:
                data = await asyncio.wait_for(reader.read(8192), timeout=3.0)
                if data:
                    banner = data.decode("utf-8", errors="replace").strip()
            except asyncio.TimeoutError:
                pass
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
        if banner or ssl_cert:
            headers = self._parse_http_headers(banner) if banner.startswith("HTTP/") else None
            return BannerResult(
                ip=ip, port=port, banner=banner or f"[SSL/TLS on port {port}]",
                service_hint=service_hint, is_ssl=True, ssl_cert=ssl_cert, headers=headers,
            )
        return None

    async def grab_multiple(self, ip: str, ports: list[int]) -> list[BannerResult]:
        tasks = [self.grab(ip, port) for port in ports]
        results = await asyncio.gather(*tasks)
        return [r for r in results if r is not None]

    @staticmethod
    def _parse_http_headers(banner: str) -> dict:
        headers = {}
        lines = banner.split("\r\n")
        if lines and lines[0].startswith("HTTP/"):
            headers["_status"] = lines[0]
        for line in lines[1:]:
            if ":" in line:
                key, _, value = line.partition(":")
                headers[key.strip().lower()] = value.strip()
            elif line == "":
                break
        return headers
