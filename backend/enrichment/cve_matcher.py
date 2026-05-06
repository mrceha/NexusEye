# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — CVE Matcher
Matches detected services/versions against known vulnerabilities.
"""
import logging
from typing import Optional

logger = logging.getLogger("nexuseye.cve")

# Simplified CVE database — maps product+version patterns to known CVEs
# In production, this would query NVD API or a local CVE database
KNOWN_VULNS = {
    ("openssh", "7."): [
        {"cve_id": "CVE-2023-38408", "severity": "high", "cvss_score": 9.8,
         "summary": "OpenSSH PKCS#11 remote code execution via forwarded agent"},
    ],
    ("openssh", "8.0"): [
        {"cve_id": "CVE-2023-48795", "severity": "medium", "cvss_score": 5.9,
         "summary": "Terrapin Attack - SSH prefix truncation"},
    ],
    ("apache httpd", "2.4.49"): [
        {"cve_id": "CVE-2021-41773", "severity": "critical", "cvss_score": 9.8,
         "summary": "Apache HTTP Server path traversal and RCE"},
    ],
    ("apache httpd", "2.4.50"): [
        {"cve_id": "CVE-2021-42013", "severity": "critical", "cvss_score": 9.8,
         "summary": "Apache HTTP Server path traversal fix bypass"},
    ],
    ("nginx", "1.18"): [
        {"cve_id": "CVE-2021-23017", "severity": "high", "cvss_score": 7.7,
         "summary": "nginx DNS resolver off-by-one heap write"},
    ],
    ("vsftpd", "2.3.4"): [
        {"cve_id": "CVE-2011-2523", "severity": "critical", "cvss_score": 10.0,
         "summary": "vsftpd 2.3.4 backdoor command execution"},
    ],
    ("proftpd", "1.3.5"): [
        {"cve_id": "CVE-2015-3306", "severity": "critical", "cvss_score": 10.0,
         "summary": "ProFTPD mod_copy remote command execution"},
    ],
    ("redis", "6."): [
        {"cve_id": "CVE-2022-0543", "severity": "critical", "cvss_score": 10.0,
         "summary": "Redis Lua sandbox escape and RCE (Debian/Ubuntu)"},
    ],
    ("mysql", "5.7"): [
        {"cve_id": "CVE-2020-14812", "severity": "medium", "cvss_score": 4.9,
         "summary": "MySQL Server Optimizer vulnerability"},
    ],
    ("elasticsearch", "7."): [
        {"cve_id": "CVE-2021-22145", "severity": "medium", "cvss_score": 6.5,
         "summary": "Elasticsearch memory disclosure via error response"},
    ],
    ("microsoft iis", "10.0"): [
        {"cve_id": "CVE-2021-31166", "severity": "critical", "cvss_score": 9.8,
         "summary": "HTTP Protocol Stack Remote Code Execution"},
    ],
}


class CVEMatcher:
    """Matches service versions against known CVEs."""

    def match_services(self, ports: list) -> list[dict]:
        """Match a list of PortInfo objects against known CVEs."""
        all_vulns = []
        seen_cves = set()

        for port_info in ports:
            product = (port_info.product or "").lower()
            version = port_info.version or ""

            for (vuln_product, vuln_version), cves in KNOWN_VULNS.items():
                if vuln_product in product and version.startswith(vuln_version):
                    for cve in cves:
                        if cve["cve_id"] not in seen_cves:
                            all_vulns.append({
                                "cve_id": cve["cve_id"],
                                "severity": cve["severity"],
                                "cvss_score": cve.get("cvss_score"),
                                "summary": cve.get("summary", ""),
                                "references": [
                                    f"https://nvd.nist.gov/vuln/detail/{cve['cve_id']}"
                                ],
                            })
                            seen_cves.add(cve["cve_id"])

        return all_vulns

    def match_single(self, product: str, version: str) -> list[dict]:
        """Match a single product/version."""
        product_lower = product.lower()
        results = []
        for (vuln_product, vuln_version), cves in KNOWN_VULNS.items():
            if vuln_product in product_lower and version.startswith(vuln_version):
                results.extend(cves)
        return results
