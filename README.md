# 🚆 RailRadar API Test & Validation Suite

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![API Status](https://img.shields.io/badge/RailRadar%20API-v1-emerald)](https://railradar.in/docs)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A comprehensive, production-grade test and benchmarking suite for the **[RailRadar API](https://railradar.in/docs)**.

This suite validates all REST endpoints, envelope structures, authentication modes, HTTP status codes, latency benchmarks, and rate limiting behaviors across Indian Railways live and static datasets.

---

## 📑 Table of Contents

- [Features](#-features)
- [Endpoints Covered](#-endpoints-covered)
- [Installation & Setup](#-installation--setup)
- [Usage Guide](#-usage-guide)
  - [Run Full Suite](#1-run-all-tests)
  - [Run Specific Category](#2-run-a-specific-category)
  - [Save Quota & Delay](#3-rate-limiting--delay-control)
  - [Export Reports (JSON & Markdown)](#4-export-test-results)
  - [Verbose Inspection](#5-verbose-response-inspection)
- [CLI Options Reference](#-cli-options-reference)
- [Standard Envelope Structure](#-standard-envelope-structure)
- [Project Structure](#-project-structure)
- [License](#-license)

---

## ✨ Features

- 🎯 **Full Coverage (38 Endpoints):** Validates all modules documented in RailRadar v1.
- 🔐 **Dual Auth Testing:** Verifies both `Authorization: Bearer <KEY>` and `x-api-key: <KEY>` headers, including negative test rejection (`401 Unauthorized`).
- ⏱️ **Rate Limit Handling:** Intelligent exponential backoff & retry mechanism to handle developer tier 10 req/min limits without failing tests.
- 📊 **Rich Terminal Output:** Colored badges (`[PASS]`, `[FAIL]`), real-time latency meters, payload summaries, and trace ID tracking.
- 📁 **Automated Export:** Exports clean Markdown (`.md`) and JSON (`.json`) test reports for CI/CD pipelines, documentation, or auditing.
- ⚡ **Category Filtering:** Ability to isolate and test specific API modules (`trains`, `stations`, `lookup`, `suburban`, `pnr`, `legacy`, `auth`) to conserve API credits.

---

## 📡 Endpoints Covered

| Category | Endpoint | Description |
|---|---|---|
| **Auth** | `GET /v1/lookup/search/stations` | Bearer Token, X-API-Key, & 401 Rejection |
| **Trains** | `GET /v1/trains/{number}` | Scheduled Timetable & Details |
| | `GET /v1/trains/{number}?haltsOnly=true` | Halts-Only Route Filter |
| | `GET /v1/trains/{number}/live` | Live Train Running Status & Delays |
| | `GET /v1/trains/{number}/route?format=geojson`| Rail GIS Track Geometry (GeoJSON) |
| | `GET /v1/trains/{number}/coaches` | Coach Composition & Rake Layout |
| | `GET /v1/trains/{number}/coaches/{station}`| Platform-specific Coach Position |
| | `GET /v1/trains/{number}/seats` | Seat Availability Forecast |
| | `GET /v1/trains/{number}/fare` | Dynamic Train Fare Calculator |
| | `GET /v1/trains/between/{from}/{to}` | Direct Trains Between Two Stations |
| **Stations** | `GET /v1/stations/{code}/trains` | Station Scheduled Timetable Board |
| | `GET /v1/stations/{code}/live?hours=4` | Live Arrivals & Departures Board |
| **Lookup & Search** | `GET /v1/lookup/search/stations?q={q}` | Station Autocomplete (<1ms) |
| | `GET /v1/lookup/search/trains?q={q}` | Train Autocomplete (<1ms) |
| | `GET /v1/lookup/stations` | Complete Station Directory |
| | `GET /v1/lookup/trains` | Complete Train Directory |
| | `GET /v1/lookup/trains/prs` | PRS Reserved Trains |
| | `GET /v1/lookup/trains/filter` | Filter Trains by Category |
| | `GET /v1/lookup/trains/categories` | Train Categories & Aggregate Counts |
| | `GET /v1/lookup/trains/types` | Train Speed Types |
| | `GET /v1/lookup/trains/ntes` | NTES Tracked Trains Directory |
| | `GET /v1/lookup/stations/ntes` | NTES Tracked Stations Directory |
| | `GET /v1/lookup/stations/compressed` | Compressed Station Stream |
| | `GET /v1/lookup/trains/compressed` | Compressed Train Stream |
| | `GET /v1/lookup/trains/prs/compressed` | Compressed PRS Stream |
| **Suburban** | `GET /v1/lookup/trains/local?city=Mumbai` | Suburban Local Train Networks |
| | `GET /v1/lookup/trains/local/cities` | Supported Local Train Cities |
| **PNR** | `GET /v1/pnr/{pnr}` | 10-Digit PNR Status Enquiry |
| | `GET /v1/pnr/{pnr}/prediction` | PNR Confirmation Probability |
| | `GET /v1/pnr/{pnr}/refund` | Cancellation & Refund Estimation |
| **Legacy Feeds** | `GET /v1/legacy/stations/all-kvs` | Key-Value Station Feed |
| | `GET /v1/legacy/trains/all-kvs` | Key-Value Train Feed |
| | `GET /v1/legacy/trains/between` | Legacy Trains Between Stations |
| | `GET /v1/legacy/modules/shipping/find-trains`| Parcel & Shipping Route Search |
| | `GET /v1/legacy/trains/live-map` | Live Map Network Snapshot |
| | `GET /v1/legacy/trains/{number}` | Full Train Details (Legacy Format) |

---

## 🚀 Installation & Setup

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd BE_PROJECT
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Key
Create a `.env` file in the root directory (or copy from `.env.example`):
```bash
cp .env.example .env
```

Add your RailRadar API Key:
```env
RAIL_RADAR_API_KEY=your_actual_api_key_here
```

*(You can get your API key from the [RailRadar Developer Dashboard](https://railradar.in/developers).)*

---

## 💻 Usage Guide

### 1. Run All Tests
Executes tests across all 38 endpoints:
```bash
python test_railradar_api.py
```

### 2. Run a Specific Category
Run only specific sections to save your API quota:
```bash
# Test only Train endpoints
python test_railradar_api.py -c trains

# Test Station departure boards
python test_railradar_api.py -c stations

# Test High-speed Search and Lookup
python test_railradar_api.py -c lookup

# Test Multiple categories together
python test_railradar_api.py -c auth -c stations
```

### 3. Rate Limiting & Delay Control
To accommodate free-tier rate limits (10 requests/min), you can specify a delay:
```bash
# Add 6 seconds delay between calls
python test_railradar_api.py --delay 6.0

# Disable automatic 429 retry
python test_railradar_api.py --no-retry
```

### 4. Export Test Results
Generate structured output files automatically:
```bash
python test_railradar_api.py --json-output railradar_report.json --md-output railradar_report.md
```

### 5. Verbose Response Inspection
View live JSON payload previews:
```bash
python test_railradar_api.py -c lookup --verbose
```

---

## ⚙️ CLI Options Reference

```text
usage: test_railradar_api.py [-h] [--api-key API_KEY] [--base-url BASE_URL]
                             [--category {auth,trains,stations,lookup,suburban,pnr,legacy}]
                             [--train TRAIN] [--station STATION] [--dest DEST]
                             [--pnr PNR] [--delay DELAY] [--no-retry]
                             [--timeout TIMEOUT] [--verbose]
                             [--json-output JSON_OUTPUT] [--md-output MD_OUTPUT]

Optional Arguments:
  -k, --api-key API_KEY      RailRadar API Key (defaults to RAIL_RADAR_API_KEY from .env)
  -u, --base-url BASE_URL    Base URL (default: https://api.railradar.in/v1)
  -c, --category CATEGORY    Specific category: auth, trains, stations, lookup, suburban, pnr, legacy
  --train TRAIN              Sample train number (default: 12952)
  --station STATION          Sample source station code (default: NDLS)
  --dest DEST                Sample destination station code (default: MMCT)
  --pnr PNR                  Sample 10-digit PNR for validation (default: 1234567890)
  -d, --delay DELAY          Delay in seconds between requests (default: 0.0)
  --no-retry                 Disable automatic backoff & retry on HTTP 429
  -t, --timeout TIMEOUT      HTTP request timeout in seconds (default: 20)
  -v, --verbose              Print response payloads in terminal
  -j, --json-output FILE     Export test results to a JSON file
  -m, --md-output FILE       Export test results to a Markdown report
```

---

## 📦 Standard Envelope Structure

All RailRadar API endpoints adhere to this standard response envelope:

```json
{
  "success": true,
  "data": {
    "trainNumber": "12952",
    "trainName": "MUMBAI RAJDHANI",
    "status": "running"
  },
  "meta": {
    "traceId": "c4b44917-8e67-4279-b1ff-97f22a5ec2ec",
    "timestamp": "2026-08-30T21:00:00+05:30",
    "executionTime": 24,
    "source": "database"
  }
}
```

---

## 📂 Project Structure

```text
BE_PROJECT/
├── test_railradar_api.py     # Main comprehensive test suite runner
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── .gitignore                # Protects secrets (.env) & ignores bytecode
├── README.md                 # Complete documentation
├── railradar_test_report.md  # Generated Markdown test report
└── railradar_test_report.json# Generated JSON test report
```

---

## 🛡️ License

This project is licensed under the MIT License.
