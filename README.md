<p align="center">
  <img src="https://img.shields.io/badge/NEXUSEYE-000000?style=for-the-badge&logoColor=white&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZD0iTTEyIDJhMTAgMTAgMCAxIDAgMTAgMTBBMTAgMTAgMCAwIDAgMTIgMnptMCAxOGE4IDggMCAxIDEgOC04IDggOCAwIDAgMS04IDh6IiBmaWxsPSIjMDBmMGZmIi8+PC9zdmc+" alt="NexusEye"/>
</p>

<h1 align="center">
  NexusEye
</h1>

<p align="center">
  <strong>The open-source internet intelligence platform.</strong><br/>
  Scan networks. Discover services. Detect vulnerabilities. Visualize everything.
</p>

<p align="center">
  <a href="https://github.com/mrceha/NexusEye/stargazers"><img src="https://img.shields.io/github/stars/mrceha/NexusEye?style=flat-square&color=00f0ff&labelColor=000" alt="Stars" /></a>
  <a href="https://github.com/mrceha/NexusEye/network/members"><img src="https://img.shields.io/github/forks/mrceha/NexusEye?style=flat-square&color=8b5cf6&labelColor=000" alt="Forks" /></a>
  <a href="https://github.com/mrceha/NexusEye/issues"><img src="https://img.shields.io/github/issues/mrceha/NexusEye?style=flat-square&color=ff2a5f&labelColor=000" alt="Issues" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-AGPL--3.0-00e676?style=flat-square&labelColor=000" alt="License" /></a>
  <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.12+-00f0ff?style=flat-square&logo=python&logoColor=white&labelColor=000" alt="Python" /></a>
  <a href="https://react.dev"><img src="https://img.shields.io/badge/React-18-61dafb?style=flat-square&logo=react&logoColor=white&labelColor=000" alt="React" /></a>
  <a href="https://fastapi.tiangolo.com"><img src="https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white&labelColor=000" alt="FastAPI" /></a>
  <a href="https://www.docker.com"><img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white&labelColor=000" alt="Docker" /></a>
</p>

<br/>

<p align="center">
  <em>Your self-hosted alternative to Shodan, Censys, and ZoomEye — built from the ground up.</em>
</p>

---

<br/>

## Overview

**NexusEye** is a full-stack internet device search engine that gives you complete visibility into network-connected devices. It combines high-performance asynchronous scanning with Elasticsearch-powered search, GeoIP enrichment, CVE detection, and a stunning real-time dashboard — all deployable with a single `docker compose up`.

Built for security researchers, penetration testers, network administrators, and anyone who needs to understand what's connected to their network.

<br/>

## ✦ Features

<table>
<tr>
<td width="50%">

### 🔎 Search Engine
- Shodan-style query syntax (`port:22 country:US`)
- Full-text banner search across millions of records
- Aggregated facets: ports, services, countries, products
- Paginated results with real-time sidebar filters

### 📡 Scanning Engine
- **Async TCP Scanner** — 500+ concurrent connections via `asyncio`
- **Banner Grabber** — Protocol-aware probes for 30+ services
- **Service Detection** — Regex-based identification with 30+ signatures
- **Nmap Integration** — Deep enumeration with OS/version detection
- **Masscan Integration** — Ultra-fast host discovery at 10K+ pps

### 🛡️ Vulnerability Detection
- Automatic CVE matching against detected services
- CVSS scoring with severity classification
- NVD reference linking for each finding

</td>
<td width="50%">

### 🌍 Intelligence & Enrichment
- **GeoIP** — Country, city, coordinates, ASN, ISP (MaxMind)
- **Reverse DNS** — Automatic hostname resolution
- **WHOIS** — Registration and ownership data
- **OS Fingerprinting** — From banners and Nmap probes

### 🗺️ Visualization
- Interactive 3D rotating globe with device plotting
- Analytics dashboard with charts and aggregations
- Real-time scan progress via WebSocket

### 🔐 Platform
- JWT authentication + API key access
- Role-based access control (user/admin)
- RESTful API with interactive Swagger docs
- Celery-powered distributed task queue
- Full Docker Compose orchestration

</td>
</tr>
</table>

<br/>

## ✦ Architecture

```
                                    ┌──────────────────────────────────────┐
                                    │         Frontend (React + Vite)      │
                                    │  Search · Device · Map · Dashboard   │
                                    └─────────────────┬────────────────────┘
                                                      │
                                              REST API │ WebSocket
                                                      │
                              ┌────────────────────────┴────────────────────────┐
                              │              Backend (FastAPI + Uvicorn)         │
                              │                                                 │
                              │   Auth   Search   Scans   Devices   Stats   WS  │
                              └──┬──────────┬───────────────┬──────────────┬────┘
                                 │          │               │              │
                          ┌──────┴───┐  ┌───┴────┐  ┌──────┴───────┐  ┌───┴────┐
                          │PostgreSQL│  │  Redis  │  │Elasticsearch │  │ Celery │
                          │          │  │         │  │              │  │Workers │
                          │  Users   │  │  Queue  │  │   Devices    │  │        │
                          │  Scans   │  │  Cache  │  │   Banners    │  │ Scans  │
                          │  Plans   │  │  PubSub │  │   Vulns      │  │ Enrich │
                          └──────────┘  └─────────┘  └──────────────┘  └────────┘
```

<br/>

## ✦ Search Syntax

NexusEye supports a powerful, composable query language:

| Filter | Example | Description |
|:-------|:--------|:------------|
| Free text | `apache` | Search banners, products, hostnames |
| `port:` | `port:443` | Filter by open port number |
| `service:` | `service:ssh` | Filter by detected service |
| `product:` | `product:nginx` | Filter by software product |
| `country:` | `country:DE` | Filter by ISO country code |
| `city:` | `city:Berlin` | Filter by city name |
| `os:` | `os:Linux` | Filter by operating system |
| `asn:` | `asn:13335` | Filter by Autonomous System Number |
| `hostname:` | `hostname:*.gov` | Filter by reverse DNS hostname |
| `has_vuln:` | `has_vuln:true` | Only devices with known CVEs |
| **Combined** | `nginx country:US port:443 has_vuln:true` | Chain any filters together |

<br/>

## ✦ Quick Start

### Prerequisites

| Requirement | Minimum |
|:------------|:--------|
| Docker & Docker Compose | v2.0+ |
| — *or* Python | 3.12+ |
| — *or* Node.js | 20+ |

### One-Command Deploy

```bash
git clone https://github.com/mrceha/NexusEye.git
cd NexusEye
cp .env.example .env
docker compose up -d
```

| Service | URL |
|:--------|:----|
| Frontend | [`http://localhost:5173`](http://localhost:5173) |
| API Docs | [`http://localhost:8000/api/docs`](http://localhost:8000/api/docs) |
| API Base | [`http://localhost:8000/api`](http://localhost:8000/api) |

### Manual Setup

<details>
<summary><strong>Backend</strong></summary>

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```
</details>

<details>
<summary><strong>Frontend</strong></summary>

```bash
cd frontend
npm install
npm run dev
```
</details>

<details>
<summary><strong>Celery Worker</strong></summary>

```bash
celery -A backend.workers.celery_app worker --loglevel=info --concurrency=4
```
</details>

<br/>

## ✦ API Reference

Full interactive docs at `/api/docs`. Key endpoints:

```http
POST   /api/auth/register        # Create account
POST   /api/auth/login            # Get JWT token
GET    /api/auth/me               # Current user profile
POST   /api/auth/regenerate-key   # New API key

GET    /api/search?q=...          # Search devices
GET    /api/devices/{ip}          # Device details
GET    /api/devices/{ip}/history  # Scan history

POST   /api/scans                 # Launch scan
GET    /api/scans                 # List scans
GET    /api/scans/{id}            # Scan details
GET    /api/scans/{id}/progress   # Live progress
DELETE /api/scans/{id}            # Cancel scan

GET    /api/stats                 # Global statistics
GET    /api/stats/geo             # GeoIP map data

WS     /ws/scans/{id}            # Real-time scan events
```

### Authentication

```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","email":"admin@nexuseye.io","password":"changeme123"}'

# Search with token
curl http://localhost:8000/api/search?q=apache \
  -H "Authorization: Bearer <token>"

# Or use API key
curl http://localhost:8000/api/search?q=port:22 \
  -H "X-API-Key: <your-api-key>"
```

<br/>

## ✦ Tech Stack

| Layer | Technology | Purpose |
|:------|:-----------|:--------|
| **Frontend** | React 18 · Vite · Framer Motion | UI with animations |
| **Charts** | Recharts | Dashboard visualizations |
| **Icons** | Lucide React | Consistent iconography |
| **Backend** | FastAPI · Uvicorn · Pydantic v2 | Async REST API |
| **Database** | PostgreSQL 16 · SQLAlchemy (async) | Users, scans, config |
| **Search** | Elasticsearch 8.x | Device indexing & queries |
| **Queue** | Celery · Redis | Distributed scan tasks |
| **Scanner** | asyncio · nmap · masscan | Network reconnaissance |
| **Auth** | JWT (python-jose) · bcrypt | Authentication |
| **GeoIP** | MaxMind GeoLite2 | Geographic enrichment |
| **Deploy** | Docker Compose | One-command orchestration |

<br/>

## ✦ Project Structure

```
NexusEye/
├── backend/
│   ├── api/
│   │   ├── routes/          # REST endpoints
│   │   │   ├── auth.py      # JWT auth & API keys
│   │   │   ├── search.py    # Elasticsearch queries
│   │   │   ├── scan.py      # Scan management
│   │   │   ├── devices.py   # Device CRUD
│   │   │   └── stats.py     # Analytics
│   │   └── websocket.py     # Real-time scan progress
│   ├── scanner/
│   │   ├── engine.py        # Scan orchestrator
│   │   ├── port_scanner.py  # Async TCP scanner
│   │   ├── banner_grabber.py# Protocol-aware grabbing
│   │   ├── service_detector.py # Signature matching
│   │   ├── nmap_wrapper.py  # Nmap integration
│   │   ├── masscan_wrapper.py # Masscan integration
│   │   └── probes.py        # Protocol probes & ports
│   ├── enrichment/
│   │   ├── geoip.py         # MaxMind GeoIP
│   │   ├── dns_resolver.py  # Reverse DNS
│   │   ├── whois_lookup.py  # WHOIS data
│   │   └── cve_matcher.py   # CVE matching engine
│   ├── models/
│   │   ├── database.py      # SQLAlchemy models
│   │   ├── schemas.py       # Pydantic schemas
│   │   └── elastic.py       # ES index mappings
│   ├── workers/
│   │   └── celery_app.py    # Celery task definitions
│   ├── config.py            # Environment config
│   ├── main.py              # FastAPI entrypoint
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   ├── pages/           # Route pages
│   │   ├── utils/           # API client & formatters
│   │   ├── App.jsx          # Root + routing
│   │   ├── main.jsx         # Entry point
│   │   └── index.css        # Design system
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml       # Full stack orchestration
├── Dockerfile.backend       # Backend container
├── .env.example             # Environment template
└── README.md
```

<br/>

## ✦ Configuration

All settings are managed via environment variables with the `NEXUSEYE_` prefix:

| Variable | Default | Description |
|:---------|:--------|:------------|
| `NEXUSEYE_SECRET_KEY` | — | App secret key |
| `NEXUSEYE_JWT_SECRET` | — | JWT signing key |
| `NEXUSEYE_POSTGRES_HOST` | `localhost` | PostgreSQL host |
| `NEXUSEYE_ES_HOST` | `localhost` | Elasticsearch host |
| `NEXUSEYE_REDIS_HOST` | `localhost` | Redis host |
| `NEXUSEYE_SCAN_CONCURRENCY` | `500` | Max concurrent connections |
| `NEXUSEYE_SCAN_TIMEOUT` | `3.0` | Per-port timeout (seconds) |
| `NEXUSEYE_SCAN_RATE_LIMIT` | `1000` | Masscan packets/sec |
| `NEXUSEYE_SCAN_MAX_TARGETS` | `65536` | Max IPs per scan |

See [`.env.example`](.env.example) for the full list.

<br/>

## ✦ Legal & Responsible Use

> **⚠️ NexusEye is intended for authorized security testing and network administration only.**

- **Only scan networks you own** or have **explicit written authorization** to test
- Unauthorized scanning of networks you do not own **may violate laws** including the CFAA (US), Computer Misuse Act (UK), and equivalent legislation worldwide
- The developers assume **no liability** for misuse of this software
- Comply with all applicable local, state, and federal laws

<br/>

## ✦ Contributing

Contributions are welcome. Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

<br/>

## ✦ License

This project is licensed under the **GNU Affero General Public License v3.0** — see the [LICENSE](LICENSE) file for details.

<br/>

---

<p align="center">
  <sub>Designed & Engineered by <a href="https://github.com/mrceha"><strong>@mrceha</strong></a></sub>
</p>
