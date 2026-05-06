# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Reverse DNS Resolver
"""
import asyncio
import socket
import logging

logger = logging.getLogger("nexuseye.dns")


async def reverse_dns_lookup(ip: str) -> list[str]:
    """Perform reverse DNS lookup for an IP address."""
    try:
        loop = asyncio.get_event_loop()
        result = await asyncio.wait_for(
            loop.run_in_executor(None, lambda: socket.gethostbyaddr(ip)),
            timeout=5.0,
        )
        hostname = result[0]
        aliases = result[1] if result[1] else []
        hostnames = [hostname] + aliases
        return [h for h in hostnames if h and h != ip]
    except (socket.herror, socket.gaierror, asyncio.TimeoutError, OSError):
        return []
    except Exception as e:
        logger.debug(f"DNS lookup failed for {ip}: {e}")
        return []


async def forward_dns_lookup(hostname: str) -> list[str]:
    """Resolve hostname to IP addresses."""
    try:
        loop = asyncio.get_event_loop()
        result = await asyncio.wait_for(
            loop.run_in_executor(
                None, lambda: socket.getaddrinfo(hostname, None, socket.AF_INET)
            ),
            timeout=5.0,
        )
        return list(set(r[4][0] for r in result))
    except Exception:
        return []
