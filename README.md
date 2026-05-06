<div align="center">

<img src="https://raw.githubusercontent.com/mrceha/NexusEye/main/frontend/public/favicon.svg" alt="NexusEye Logo" width="120" height="120" />

# ＮＥＸＵＳＥＹＥ

**The Ultimate Open-Source Internet Intelligence Platform.**

[![License: AGPL 3.0](https://img.shields.io/badge/License-AGPL%203.0-00f0ff.svg?style=for-the-badge&logoColor=white&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZD0iTTEyIDJhMTAgMTAgMCAxIDAgMTAgMTBBMTAgMTAgMCAwIDAgMTIgMnptMCAxOGE4IDggMCAxIDEgOC04IDggOCAwIDAgMS04IDh6IiBmaWxsPSIjZmZmIi8+PC9zdmc+)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12+-8b5cf6.svg?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![React](https://img.shields.io/badge/React-18-ff2a5f.svg?style=for-the-badge&logo=react&logoColor=white)](https://react.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-00e676.svg?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Docker Ready](https://img.shields.io/badge/Docker-Ready-2496ED.svg?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com)

<br/>

> **Scan networks. Discover services. Detect vulnerabilities. Visualize everything.**<br/>
> NexusEye is your self-hosted, ultra-premium alternative to Shodan and Censys, built entirely from the ground up.

<br/>

[Features](#-features) •
[Architecture](#-architecture) •
[Quick Start](#-quick-start) •
[Search Syntax](#-search-syntax) •
[API Reference](#-api-reference)

</div>

---

<br/>

## ✨ Features

NexusEye isn't just a scanner; it's a complete, end-to-end intelligence engine wrapped in an editorial, cyber-luxury interface.

<table>
<tr>
<td width="50%" valign="top">

### 🔍 Unparalleled Visibility
* **Shodan-Style Search:** Query `port:22 country:US` and search millions of banners instantly.
* **Elasticsearch Core:** Lightning-fast full-text search across aggregated device data.
* **Faceted Filtering:** Drill down by open ports, detected services, countries, and products.

### 📡 High-Velocity Scanning
* **Async TCP Engine:** Achieve 500+ concurrent connections via Python `asyncio`.
* **Deep Probing:** Protocol-aware banner grabber designed for 30+ services (HTTP, SSH, Redis, etc.).
* **Nmap & Masscan Integrated:** Leverage industry-standard tools for deep OS fingerprinting and ultra-fast discovery.

</td>
<td width="50%" valign="top">

### 🛡️ Threat Intelligence
* **Automated CVE Matching:** Instantly cross-reference detected services with known vulnerabilities.
* **CVSS Scoring:** Prioritize threats with built-in severity classification and NVD linking.
* **Geo & Network Enrichment:** Automatic MaxMind GeoIP (City/ASN), reverse DNS, and WHOIS lookups.

### 💎 Premium Interface
* **React + Framer Motion:** A buttery-smooth, cinematic user experience.
* **Interactive 3D Globe:** Visualize your targets globally in real-time.
* **Live Dashboards:** WebSocket-powered scan progress and deep analytical aggregations.

</td>
</tr>
</table>

<br/>

## 🏗️ Architecture

NexusEye employs a highly scalable, distributed microservices architecture, orchestrated via Docker Compose.

```mermaid
graph TD
    %% Styling
    classDef frontend fill:#0a0a0a,stroke:#00f0ff,stroke-width:2px,color:#fff;
    classDef api fill:#0a0a0a,stroke:#8b5cf6,stroke-width:2px,color:#fff;
    classDef worker fill:#0a0a0a,stroke:#ff2a5f,stroke-width:2px,color:#fff;
    classDef db fill:#0a0a0a,stroke:#00e676,stroke-width:2px,color:#fff;

    %% Nodes
    UI[Frontend<br/>React / Vite / Framer]:::frontend
    API[Backend API<br/>FastAPI / Uvicorn]:::api
    Worker[Celery Workers<br/>Async Scanner]:::worker
    
    PG[(PostgreSQL<br/>Users & Scans)]:::db
    ES[(Elasticsearch<br/>Devices & Banners)]:::db
    Redis[(Redis<br/>Queue & PubSub)]:::db

    %% Connections
    UI <-->|REST / WebSockets| API
    API -->|Read/Write| PG
    API -->|Search/Index| ES
    API -->|Enqueue Tasks| Redis
    
    Redis -->|Dequeue Tasks| Worker
    Worker -->|Index Results| ES
    Worker -->|Update Status| PG
    Worker -->|Progress Events| Redis
```

<br/>

## 🚀 Quick Start

Deploy the entire stack—database, search engine, task queue, backend, and frontend—in minutes.

### Prerequisites

Ensure you have **Docker** and **Docker Compose (v2.0+)** installed.

### One-Command Deployment

```bash
# 1. Clone the repository
git clone https://github.com/mrceha/NexusEye.git
cd NexusEye

# 2. Copy the environment template
cp .env.example .env

# 3. Launch the stack in detached mode
docker compose up -d
```

### Accessing the Platform

| Service | Address | Description |
| :--- | :--- | :--- |
| **Frontend UI** | [http://localhost:5173](http://localhost:5173) | The primary user interface. |
| **API Docs** | [http://localhost:8000/api/docs](http://localhost:8000/api/docs) | Interactive Swagger documentation. |

<details>
<summary><strong>🔧 Manual Setup Instructions (For Development)</strong></summary>

<br/>

If you prefer to run the services locally without Docker:

**1. Backend & Worker**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Start API
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# Start Celery Worker (in a new terminal)
celery -A backend.workers.celery_app worker --loglevel=info --concurrency=4
```

**2. Frontend**
```bash
cd frontend
npm install
npm run dev
```
</details>

<br/>

## 🔎 Search Syntax

NexusEye features a robust, composable query language designed for precision.

| Filter | Example | Description |
| :--- | :--- | :--- |
| **Free Text** | `apache` | Search across all banners, products, and hostnames. |
| **Port** | `port:443` | Filter by a specific open port. |
| **Service** | `service:ssh` | Filter by the detected protocol/service. |
| **Product** | `product:nginx` | Filter by the identified software product. |
| **Location** | `country:DE` <br/> `city:Berlin` | Filter by ISO country code or specific city. |
| **Network** | `asn:13335` <br/> `hostname:*.gov` | Filter by Autonomous System Number or reverse DNS. |
| **Threats** | `has_vuln:true` | Restrict results to devices with known CVEs. |
| **Chained** | `nginx country:US port:443 has_vuln:true` | Combine any number of filters for extreme granularity. |

<br/>

## 🔌 API Reference

NexusEye provides a fully documented RESTful API. Below are the core endpoints. See `/api/docs` for the complete specification.

```http
# Authentication
POST   /api/auth/register        # Create a new user account
POST   /api/auth/login           # Obtain a JWT access token
GET    /api/auth/me              # Retrieve the current user profile
POST   /api/auth/regenerate-key  # Generate a new static API key

# Intelligence
GET    /api/search?q=...         # Query the Elasticsearch device index
GET    /api/devices/{ip}         # Retrieve detailed intelligence for a single IP
GET    /api/stats                # Retrieve global statistical aggregations
GET    /api/stats/geo            # Retrieve geolocation data for 3D mapping

# Scanning Operations
POST   /api/scans                # Dispatch a new network scan task
GET    /api/scans                # List historical scan jobs
GET    /api/scans/{id}/progress  # Poll for live scan progress
DELETE /api/scans/{id}           # Abort an ongoing scan
```

<br/>

## 🛠️ Tech Stack

| Domain | Technologies Used |
| :--- | :--- |
| **Frontend** | React 18, Vite, Framer Motion, Recharts, Lucide Icons |
| **Backend API** | Python 3.12, FastAPI, Uvicorn, Pydantic v2 |
| **Database** | PostgreSQL 16, SQLAlchemy (asyncio) |
| **Search Engine** | Elasticsearch 8.x |
| **Task Queue** | Celery, Redis |
| **Reconnaissance** | Asyncio TCP, Nmap, Masscan, Python-Jose (JWT) |
| **Enrichment** | MaxMind GeoLite2, CVEDetails |
| **Deployment** | Docker, Docker Compose |

<br/>

## ⚖️ Legal & Responsible Use

> **⚠️ WARNING:** NexusEye is a powerful network reconnaissance tool. It is intended strictly for authorized security testing, penetration testing engagements, and network administration.

*   **You must obtain explicit, written authorization** before scanning any network or device you do not own.
*   Unauthorized scanning may constitute a criminal offense under laws such as the CFAA (US) or Computer Misuse Act (UK).
*   The developers and maintainers assume **zero liability** for any misuse, damage, or legal consequences resulting from the use of this software.

<br/>

---

<div align="center">

### 📝 License & Attribution

This project is licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)**.
<br/>See the [LICENSE](LICENSE) file for the full text.

**IMPORTANT:** Use of this software requires strict compliance with the [NOTICE](NOTICE) file, which mandates clear, unmodified attribution to the original author in all source code, documentation, and user interfaces.

<br/>

**Designed, Architected, and Engineered by**<br/>
[**@mrceha**](https://github.com/mrceha)

</div>
