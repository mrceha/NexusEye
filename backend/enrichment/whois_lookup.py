# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — WHOIS Lookup
"""
import asyncio
import logging

logger = logging.getLogger("nexuseye.whois")


async def whois_lookup(ip: str) -> dict:
    """Perform WHOIS lookup for an IP address using system whois command."""
    try:
        proc = await asyncio.create_subprocess_exec(
            "whois", ip,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=10.0)
        output = stdout.decode("utf-8", errors="replace")

        result = {"raw": output[:4096]}
        for line in output.split("\n"):
            line = line.strip()
            if ":" in line and not line.startswith("%") and not line.startswith("#"):
                key, _, value = line.partition(":")
                key = key.strip().lower().replace(" ", "_")
                value = value.strip()
                if key and value and key not in result:
                    result[key] = value

        return result
    except Exception as e:
        logger.debug(f"WHOIS lookup failed for {ip}: {e}")
        return {}
