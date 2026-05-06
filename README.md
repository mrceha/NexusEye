<div align="center">

# ＮＥＸＵＳＥＹＥ

**The Self-Hosted Internet Intelligence Engine**

<img src="docs/assets/hero.png" width="100%" alt="NexusEye Interface" style="border-radius: 12px; margin: 20px 0; box-shadow: 0 0 40px rgba(0, 240, 255, 0.2);" />

[![License](https://img.shields.io/badge/License-AGPL%203.0-00f0ff.svg?style=for-the-badge&logoColor=white)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12+-8b5cf6.svg?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-ff2a5f.svg?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-00e676.svg?style=for-the-badge&logo=react&logoColor=white)](https://react.dev)

> *Unprecedented visibility into internet-connected devices. Discover services, aggregate banners, and match vulnerabilities at scale—all from your own infrastructure.*

</div>

---

## ⚡ What is NexusEye?

NexusEye is an **open-source, high-performance reconnaissance platform** designed to be your private alternative to tools like Shodan, Censys, or ZoomEye. 

Built for penetration testers, security researchers, and network administrators, it combines an asynchronous network scanning engine with an Elasticsearch-powered analytical backend and a cinematic, cyber-luxury frontend interface.

### The Problem It Solves
Public search engines rate-limit your queries, obscure data behind enterprise paywalls, and force you to share your reconnaissance targets with a third party. NexusEye brings that capability **in-house**. You define the targets, you control the data, and you search without limits.

<br/>

## 🎯 Key Capabilities

<table>
<tr>
<td width="50%" valign="top">

### 🔍 Deep Search Capabilities
* **Elasticsearch Core:** Lightning-fast full-text search across aggregated device data.
* **Granular Queries:** Search by `port:22`, `country:US`, `service:ssh`, or `has_vuln:true`.
* **Faceted Filtering:** Real-time sidebars allowing you to drill down into millions of records.

### 📡 High-Velocity Async Scanner
* **Concurrent Execution:** Achieve 500+ concurrent TCP connections via Python `asyncio`.
* **Protocol-Aware Grabbing:** Automatically interact with and pull banners from 30+ services.
* **Masscan & Nmap Integration:** Leverage industry-standard tools for extreme host discovery and deep OS fingerprinting.

</td>
<td width="50%" valign="top">

### 🛡️ Automated Threat Intelligence
* **CVE Matching Engine:** Instantly cross-reference detected services and versions with known vulnerabilities.
* **CVSS Scoring:** Prioritize critical threats with built-in severity classification.
* **Global Enrichment:** Automatic MaxMind GeoIP (City/ASN), reverse DNS, and WHOIS lookups applied to every discovered host.

### 💎 Elite Visual Interface
* **Cyber-Luxury Aesthetic:** A premium dark-mode UI built with React and Framer Motion.
* **Interactive 3D Globe:** Visualize your reconnaissance targets globally in real-time.
* **Live WebSockets:** Watch scan progress, discoveries, and metrics update instantly on your dashboard.

</td>
</tr>
</table>

<br/>

## 🏗️ System Architecture

NexusEye employs a scalable microservices architecture orchestrated via Docker Compose.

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

## 🚀 Deployment Guide

Deploy the entire stack—database, search engine, task queue, backend, and frontend—in minutes using Docker.

### Prerequisites
* Docker
* Docker Compose (v2.0+)

### 1-Minute Launch

```bash
# 1. Clone the repository
git clone https://github.com/mrceha/NexusEye.git
cd NexusEye

# 2. Copy the environment template
cp .env.example .env

# 3. Launch the entire stack in detached mode
docker compose up -d
```

### Access Points

| Service | Local URL | Description |
| :--- | :--- | :--- |
| **Frontend UI** | [http://localhost:5173](http://localhost:5173) | The primary user interface. |
| **API Docs** | [http://localhost:8000/api/docs](http://localhost:8000/api/docs) | Interactive Swagger documentation. |

<br/>

## 🔎 Advanced Search Syntax

The NexusEye search bar supports a powerful, composable query language designed for precision targeting.

| Filter | Example | Description |
| :--- | :--- | :--- |
| **Free Text** | <kbd>apache</kbd> | Search across all banners, products, and hostnames. |
| **Port** | <kbd>port:443</kbd> | Filter by a specific open TCP/UDP port. |
| **Service** | <kbd>service:ssh</kbd> | Filter by the detected protocol/service signature. |
| **Product** | <kbd>product:nginx</kbd> | Filter by the identified software product name. |
| **Location** | <kbd>country:DE</kbd> | Filter by ISO 3166-1 alpha-2 country code. |
| **Network** | <kbd>asn:13335</kbd> | Filter by Autonomous System Number. |
| **Threats** | <kbd>has_vuln:true</kbd> | Restrict results to devices with known CVEs. |
| **Chained** | <kbd>nginx country:US port:443 has_vuln:true</kbd> | Combine any number of filters for extreme granularity. |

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
