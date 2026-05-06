# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Service Detection
Identifies services from banners using signature matching.
"""
import re
from typing import Optional
from dataclasses import dataclass


@dataclass
class ServiceInfo:
    service: str
    product: Optional[str] = None
    version: Optional[str] = None
    os: Optional[str] = None
    cpe: Optional[str] = None
    extra: Optional[str] = None


# Service signature patterns: (regex_pattern, service, product_group, version_group)
SIGNATURES = [
    # SSH
    (r"SSH-[\d.]+-OpenSSH[_\s]?([\w.]+)?", "ssh", "OpenSSH", 1),
    (r"SSH-[\d.]+-dropbear[_\s]?([\w.]+)?", "ssh", "Dropbear", 1),
    (r"SSH-[\d.]+-libssh[_\s]?([\w.]+)?", "ssh", "libssh", 1),
    (r"SSH-", "ssh", None, None),
    # HTTP servers
    (r"Server:\s*Apache/([\d.]+)", "http", "Apache httpd", 1),
    (r"Server:\s*nginx/([\d.]+)", "http", "nginx", 1),
    (r"Server:\s*Microsoft-IIS/([\d.]+)", "http", "Microsoft IIS", 1),
    (r"Server:\s*LiteSpeed", "http", "LiteSpeed", None),
    (r"Server:\s*cloudflare", "http", "Cloudflare", None),
    (r"Server:\s*openresty/([\d.]+)", "http", "OpenResty", 1),
    (r"Server:\s*Caddy", "http", "Caddy", None),
    (r"HTTP/[\d.]+\s+\d+", "http", None, None),
    # FTP
    (r"220.*vsftpd\s+([\d.]+)", "ftp", "vsftpd", 1),
    (r"220.*ProFTPD\s+([\d.]+)", "ftp", "ProFTPD", 1),
    (r"220.*Pure-FTPd", "ftp", "Pure-FTPd", None),
    (r"220.*FileZilla Server\s+([\d.]+)", "ftp", "FileZilla Server", 1),
    (r"220", "ftp", None, None),
    # SMTP
    (r"220.*Postfix", "smtp", "Postfix", None),
    (r"220.*Exim\s+([\d.]+)", "smtp", "Exim", 1),
    (r"220.*Microsoft ESMTP", "smtp", "Microsoft Exchange", None),
    # Databases
    (r"mysql_native_password", "mysql", "MySQL", None),
    (r"MariaDB", "mysql", "MariaDB", None),
    (r"PostgreSQL", "postgresql", "PostgreSQL", None),
    (r"redis_version:([\d.]+)", "redis", "Redis", 1),
    (r"\$MongoDB", "mongodb", "MongoDB", None),
    (r"ismaster", "mongodb", "MongoDB", None),
    # Other
    (r"RFB\s+([\d.]+)", "vnc", "VNC", 1),
    (r"220.*vsFTPd", "ftp", "vsftpd", None),
    (r"RTSP/1\.0", "rtsp", "RTSP", None),
    (r"SIP/2\.0", "sip", "SIP", None),
    (r"Elasticsearch", "elasticsearch", "Elasticsearch", None),
    (r'"name"\s*:\s*".*".*"cluster_name"', "elasticsearch", "Elasticsearch", None),
    (r"Docker", "docker", "Docker", None),
    (r"Kubernetes", "kubernetes", "Kubernetes", None),
    (r"STAT pid \d+", "memcached", "Memcached", None),
]

# Port → default service mapping (fallback)
PORT_SERVICE_MAP = {
    21: "ftp", 22: "ssh", 23: "telnet", 25: "smtp", 53: "dns",
    80: "http", 110: "pop3", 111: "rpcbind", 119: "nntp", 135: "msrpc",
    139: "netbios-ssn", 143: "imap", 161: "snmp", 389: "ldap",
    443: "https", 445: "smb", 465: "smtps", 514: "syslog",
    554: "rtsp", 587: "smtp", 631: "ipp", 993: "imaps", 995: "pop3s",
    1080: "socks", 1433: "mssql", 1521: "oracle", 1723: "pptp",
    1883: "mqtt", 2049: "nfs", 2375: "docker", 2376: "docker",
    3306: "mysql", 3389: "rdp", 5060: "sip", 5432: "postgresql",
    5672: "amqp", 5900: "vnc", 5984: "couchdb", 6379: "redis",
    6443: "kubernetes", 8080: "http-proxy", 8443: "https-alt",
    9200: "elasticsearch", 9300: "elasticsearch", 11211: "memcached",
    27017: "mongodb", 27018: "mongodb", 50000: "sap",
}


def detect_service(banner: str, port: int) -> ServiceInfo:
    """Detect service from banner content and port number."""
    if not banner:
        service = PORT_SERVICE_MAP.get(port, "unknown")
        return ServiceInfo(service=service)
    
    for pattern, service, product, ver_group in SIGNATURES:
        match = re.search(pattern, banner, re.IGNORECASE)
        if match:
            version = None
            if ver_group is not None:
                try:
                    version = match.group(ver_group)
                except (IndexError, AttributeError):
                    pass
            return ServiceInfo(service=service, product=product, version=version)
    
    # Fallback to port-based detection
    service = PORT_SERVICE_MAP.get(port, "unknown")
    return ServiceInfo(service=service)


def detect_os_from_banner(banner: str) -> Optional[str]:
    """Try to detect OS from banner content."""
    os_patterns = [
        (r"Ubuntu", "Linux/Ubuntu"),
        (r"Debian", "Linux/Debian"),
        (r"CentOS", "Linux/CentOS"),
        (r"Red Hat", "Linux/RHEL"),
        (r"FreeBSD", "FreeBSD"),
        (r"Windows", "Windows"),
        (r"Win32|Win64", "Windows"),
        (r"Darwin", "macOS"),
        (r"Linux", "Linux"),
        (r"Unix", "Unix"),
    ]
    for pattern, os_name in os_patterns:
        if re.search(pattern, banner, re.IGNORECASE):
            return os_name
    return None
