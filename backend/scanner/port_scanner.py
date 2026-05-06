# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Async TCP Port Scanner
High-performance port scanning using asyncio with semaphore-controlled concurrency.
"""
import asyncio
import logging
from dataclasses import dataclass
from typing import Optional, Callable, Awaitable

from backend.config import get_settings

settings = get_settings()
logger = logging.getLogger("nexuseye.scanner")


@dataclass
class PortResult:
    """Result of a single port scan."""
    ip: str
    port: int
    is_open: bool
    protocol: str = "tcp"
    banner: Optional[str] = None
    error: Optional[str] = None


class AsyncPortScanner:
    """
    High-performance async TCP port scanner.
    Uses asyncio.open_connection with semaphore for controlled concurrency.
    """
    
    def __init__(
        self,
        concurrency: int = None,
        timeout: float = None,
        on_port_found: Optional[Callable] = None,
    ):
        self.concurrency = concurrency or settings.SCAN_CONCURRENCY
        self.timeout = timeout or settings.SCAN_TIMEOUT
        self.semaphore = asyncio.Semaphore(self.concurrency)
        self.on_port_found = on_port_found
        self._scanned_count = 0
        self._open_count = 0
        self._total = 0
    
    async def scan_port(self, ip: str, port: int) -> PortResult:
        """Scan a single port on a target IP."""
        async with self.semaphore:
            try:
                conn = asyncio.open_connection(ip, port)
                reader, writer = await asyncio.wait_for(conn, timeout=self.timeout)
                
                # Try passive banner grab (read what the server sends)
                banner = None
                try:
                    data = await asyncio.wait_for(reader.read(4096), timeout=2.0)
                    if data:
                        banner = data.decode("utf-8", errors="replace").strip()
                except (asyncio.TimeoutError, Exception):
                    pass
                
                writer.close()
                try:
                    await writer.wait_closed()
                except Exception:
                    pass
                
                self._open_count += 1
                result = PortResult(ip=ip, port=port, is_open=True, banner=banner)
                
                # Callback for real-time reporting
                if self.on_port_found:
                    await self.on_port_found(result)
                
                return result
                
            except (asyncio.TimeoutError, ConnectionRefusedError, OSError) as e:
                return PortResult(ip=ip, port=port, is_open=False, error=str(type(e).__name__))
            except Exception as e:
                return PortResult(ip=ip, port=port, is_open=False, error=str(e))
            finally:
                self._scanned_count += 1
    
    async def scan_host(self, ip: str, ports: list[int]) -> list[PortResult]:
        """Scan multiple ports on a single host. Returns only open ports."""
        self._scanned_count = 0
        self._open_count = 0
        self._total = len(ports)
        
        logger.info(f"Scanning {ip} — {len(ports)} ports (concurrency: {self.concurrency})")
        
        tasks = [self.scan_port(ip, port) for port in ports]
        results = await asyncio.gather(*tasks)
        
        open_ports = [r for r in results if r.is_open]
        logger.info(f"Scan complete: {ip} — {len(open_ports)} open ports found")
        
        return open_ports
    
    async def scan_hosts(
        self,
        targets: list[str],
        ports: list[int],
        progress_callback: Optional[Callable] = None,
    ) -> dict[str, list[PortResult]]:
        """Scan multiple hosts. Returns dict of IP → open port results."""
        results = {}
        total_hosts = len(targets)
        
        for i, ip in enumerate(targets):
            host_results = await self.scan_host(ip, ports)
            if host_results:
                results[ip] = host_results
            
            if progress_callback:
                await progress_callback(
                    scanned=i + 1,
                    total=total_hosts,
                    current_ip=ip,
                    open_ports=len(host_results),
                )
        
        return results
    
    @property
    def progress(self) -> float:
        """Current scan progress as percentage."""
        if self._total == 0:
            return 0.0
        return (self._scanned_count / self._total) * 100
    
    @property
    def stats(self) -> dict:
        return {
            "scanned": self._scanned_count,
            "total": self._total,
            "open": self._open_count,
            "progress": self.progress,
        }
