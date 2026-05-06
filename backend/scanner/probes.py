# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Protocol-Specific Probes for Banner Grabbing
"""

# Maps port → probe data to send for triggering a banner response
# Format: (probe_bytes, is_ssl, description)

PROBES = {
    # HTTP
    80: (b"GET / HTTP/1.1\r\nHost: {host}\r\nUser-Agent: NexusEye/1.0\r\nAccept: */*\r\nConnection: close\r\n\r\n", False, "HTTP"),
    8080: (b"GET / HTTP/1.1\r\nHost: {host}\r\nUser-Agent: NexusEye/1.0\r\nAccept: */*\r\nConnection: close\r\n\r\n", False, "HTTP-Alt"),
    8443: (b"GET / HTTP/1.1\r\nHost: {host}\r\nUser-Agent: NexusEye/1.0\r\nAccept: */*\r\nConnection: close\r\n\r\n", True, "HTTPS-Alt"),
    443: (b"GET / HTTP/1.1\r\nHost: {host}\r\nUser-Agent: NexusEye/1.0\r\nAccept: */*\r\nConnection: close\r\n\r\n", True, "HTTPS"),
    
    # FTP
    21: (None, False, "FTP"),  # FTP sends banner on connect
    
    # SSH
    22: (None, False, "SSH"),  # SSH sends banner on connect
    
    # Telnet
    23: (None, False, "Telnet"),
    
    # SMTP
    25: (None, False, "SMTP"),
    587: (None, False, "SMTP-Submission"),
    465: (None, True, "SMTPS"),
    
    # DNS
    53: (b"\x00\x1e\xb2\x5c\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00\x07version\x04bind\x00\x00\x10\x00\x03", False, "DNS"),
    
    # POP3
    110: (None, False, "POP3"),
    995: (None, True, "POP3S"),
    
    # IMAP
    143: (None, False, "IMAP"),
    993: (None, True, "IMAPS"),
    
    # MySQL
    3306: (None, False, "MySQL"),
    
    # PostgreSQL
    5432: (b"\x00\x00\x00\x08\x04\xd2\x16\x2f", False, "PostgreSQL"),  # SSLRequest
    
    # Redis
    6379: (b"INFO\r\n", False, "Redis"),
    
    # MongoDB
    27017: (
        b"\x41\x00\x00\x00\x3a\x30\x00\x00\xff\xff\xff\xff\xd4\x07\x00\x00"
        b"\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00"
        b"\x01\x00\x00\x00\x15\x00\x00\x00\x10ismaster\x00\x01\x00\x00\x00\x00",
        False, "MongoDB"
    ),
    
    # RDP
    3389: (
        b"\x03\x00\x00\x13\x0e\xe0\x00\x00\x00\x00\x00\x01\x00\x08\x00\x03\x00\x00\x00",
        False, "RDP"
    ),
    
    # VNC
    5900: (None, False, "VNC"),
    5901: (None, False, "VNC"),
    
    # SNMP
    161: (
        b"\x30\x26\x02\x01\x01\x04\x06public\x01\x00\x02\x01\x00\x02\x01\x00"
        b"\x30\x18\x30\x16\x06\x08\x2b\x06\x01\x02\x01\x01\x01\x00\x05\x00",
        False, "SNMP"
    ),
    
    # Elasticsearch
    9200: (b"GET / HTTP/1.1\r\nHost: {host}\r\nAccept: application/json\r\nConnection: close\r\n\r\n", False, "Elasticsearch"),
    
    # Docker
    2375: (b"GET /version HTTP/1.1\r\nHost: {host}\r\nAccept: application/json\r\nConnection: close\r\n\r\n", False, "Docker"),
    2376: (b"GET /version HTTP/1.1\r\nHost: {host}\r\nAccept: application/json\r\nConnection: close\r\n\r\n", True, "Docker-TLS"),
    
    # Kubernetes
    6443: (b"GET /version HTTP/1.1\r\nHost: {host}\r\nAccept: application/json\r\nConnection: close\r\n\r\n", True, "Kubernetes"),
    
    # Memcached
    11211: (b"stats\r\n", False, "Memcached"),
    
    # RTSP (IP cameras)
    554: (b"OPTIONS rtsp://{host}:554 RTSP/1.0\r\nCSeq: 1\r\n\r\n", False, "RTSP"),
    
    # SIP
    5060: (b"OPTIONS sip:nm@{host} SIP/2.0\r\nVia: SIP/2.0/TCP nm;branch=foo\r\nFrom: <sip:nm@nm>;tag=root\r\nTo: <sip:nm2@{host}>\r\nCall-ID: 50000\r\nCSeq: 42 OPTIONS\r\nMax-Forwards: 70\r\nContent-Length: 0\r\nContact: <sip:nm@nm>\r\nAccept: application/sdp\r\n\r\n", False, "SIP"),
}

# Top port presets
TOP_100_PORTS = [
    7, 9, 13, 21, 22, 23, 25, 26, 37, 53, 79, 80, 81, 88, 106, 110, 111,
    113, 119, 135, 139, 143, 144, 179, 199, 389, 427, 443, 444, 445, 465,
    513, 514, 515, 543, 544, 548, 554, 587, 631, 646, 873, 990, 993, 995,
    1025, 1026, 1027, 1028, 1029, 1110, 1433, 1720, 1723, 1755, 1900,
    2000, 2001, 2049, 2121, 2717, 3000, 3128, 3306, 3389, 3986, 4899,
    5000, 5009, 5051, 5060, 5101, 5190, 5357, 5432, 5631, 5666, 5800,
    5900, 6000, 6001, 6646, 7070, 8000, 8008, 8009, 8080, 8081, 8443,
    8888, 9100, 9999, 10000, 32768, 49152, 49153, 49154, 49155, 49156,
    49157,
]

TOP_1000_PORTS = sorted(set(TOP_100_PORTS + list(range(1, 1025)) + [
    1080, 1194, 1241, 1311, 1434, 1521, 1604, 1723, 1741, 1812, 1813,
    1883, 1900, 2000, 2049, 2082, 2083, 2086, 2087, 2096, 2222, 2375,
    2376, 3000, 3128, 3268, 3269, 3306, 3389, 3690, 4000, 4243, 4443,
    4567, 4711, 4712, 4993, 5000, 5001, 5003, 5004, 5060, 5061, 5222,
    5223, 5228, 5269, 5280, 5432, 5500, 5601, 5672, 5900, 5901, 5984,
    5985, 5986, 6000, 6001, 6379, 6443, 6660, 6661, 6662, 6663, 6664,
    6665, 6666, 6667, 6668, 6669, 6697, 6881, 6999, 7000, 7001, 7002,
    7199, 7474, 7547, 7648, 7649, 8000, 8008, 8009, 8010, 8069, 8080,
    8081, 8083, 8086, 8087, 8088, 8089, 8090, 8091, 8123, 8139, 8140,
    8181, 8333, 8334, 8443, 8444, 8471, 8545, 8834, 8880, 8888, 8983,
    9000, 9001, 9042, 9043, 9060, 9080, 9090, 9091, 9100, 9200, 9300,
    9418, 9443, 9876, 9999, 10000, 10250, 10443, 11211, 11300, 11371,
    12345, 13579, 14147, 16080, 18080, 18091, 18092, 20000, 25565, 27017,
    27018, 27019, 28015, 28017, 30000, 32400, 33060, 33848, 35357, 37777,
    44443, 47808, 49152, 50000, 50030, 50060, 50070, 50075, 50090, 54321,
    55553, 55555, 61616, 62078,
]))


def get_probe_for_port(port: int, host: str = "127.0.0.1"):
    """Get probe data for a given port."""
    if port in PROBES:
        probe_data, is_ssl, desc = PROBES[port]
        if probe_data and b"{host}" in probe_data:
            probe_data = probe_data.replace(b"{host}", host.encode())
        return probe_data, is_ssl, desc
    return None, False, "unknown"


def get_ports_for_scan_type(scan_type: str, custom_ports: str = None) -> list[int]:
    """Get port list based on scan type."""
    if scan_type == "quick":
        return TOP_100_PORTS
    elif scan_type == "standard":
        return TOP_1000_PORTS
    elif scan_type == "deep":
        return list(range(1, 65536))
    elif scan_type == "custom" and custom_ports:
        return parse_port_string(custom_ports)
    return TOP_100_PORTS


def parse_port_string(port_str: str) -> list[int]:
    """Parse port string like '22,80,443,1000-2000' into list of ints."""
    ports = set()
    for part in port_str.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            for p in range(int(start), int(end) + 1):
                if 1 <= p <= 65535:
                    ports.add(p)
        else:
            p = int(part)
            if 1 <= p <= 65535:
                ports.add(p)
    return sorted(ports)
