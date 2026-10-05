# RailRadar API Comprehensive Test Report

- **Generated:** 2026-08-30 21:06:22
- **Base URL:** `https://api.railradar.in/v1`
- **Total Tests:** 38
- **Passed:** 34 (89.5%)
- **Average Latency:** 1259.9 ms

| Status | Category | Test Name | Endpoint | Status Code | Latency (ms) | Notes |
|---|---|---|---|---|---|---|
| PASS | Authentication | Bearer Token Auth | `GET /lookup/search/stations` | 200 | 419.8 | Array (6 items) |
| PASS | Authentication | X-API-Key Header Auth | `GET /lookup/search/stations` | 200 | 482.7 | Array (6 items) |
| PASS | Authentication | Invalid Key Rejection | `GET /lookup/search/stations` | 401 | 745.3 | Err: UNAUTHORIZED |
| PASS | Trains | Train Timetable & Details | `GET /trains/12952` | 200 | 498.5 | Dict: [train, route] |
| PASS | Trains | Train Halts Only | `GET /trains/12952` | 200 | 565.9 | Dict: [train, route] |
| PASS | Trains | Live Running Status | `GET /trains/12952/live` | 200 | 4913.3 | Dict: [trainNumber, trainName, startDate] |
| PASS | Trains | Route Track Geometry (GIS) | `GET /trains/12952/route` | 200 | 535.5 | Dict: [trainNumber, format, geojson] |
| PASS | Trains | Coach Composition & Layout | `GET /trains/12952/coaches` | 200 | 2420.4 | Dict: [trainNumber, trainName, sourceStation] |
| PASS | Trains | Station Coach Position | `GET /trains/12952/coaches/NDLS` | 200 | 611.5 | Dict: [trainNumber, trainName, station] |
| PASS | Trains | Seat Availability Forecast | `GET /trains/12952/seats` | 200 | 784.6 | Dict: [trainNumber, trainName, quotaCode] |
| PASS | Trains | Train Fare Calculator | `GET /trains/12952/fare` | 200 | 941.0 | Dict: [trainNumber, trainName, distance] |
| FAIL | Trains | Trains Between Stations | `GET /trains/between/NDLS/MMCT` | 429 | 747.8 | API Error: {'code': 'TOO_MANY_REQUESTS', 'message': 'Rate limit exceeded. Maximum 10 requests per minute.'} |
| PASS | Stations | Station Timetable Board | `GET /stations/NDLS/trains` | 200 | 912.4 | Dict: [station, trains, count] |
| PASS | Stations | Live Arrivals & Departures | `GET /stations/NDLS/live` | 200 | 1497.6 | Dict: [station, window, trains] |
| PASS | Lookup | Station Autocomplete (<1ms) | `GET /lookup/search/stations` | 200 | 1582.3 | Array (6 items) |
| PASS | Lookup | Train Autocomplete (<1ms) | `GET /lookup/search/trains` | 200 | 1252.2 | Array (10 items) |
| PASS | Lookup | Station Directory | `GET /lookup/stations` | 200 | 1477.7 | Dict: [AA, AABH, AADR] |
| PASS | Lookup | Train Directory | `GET /lookup/trains` | 200 | 716.1 | Dict: [10103, 10104, 10105] |
| PASS | Lookup | PRS Reserved Trains | `GET /lookup/trains/prs` | 200 | 765.2 | Dict: [10103, 10104, 10105] |
| PASS | Lookup | Filter Trains by Type | `GET /lookup/trains/filter` | 200 | 589.0 | Array (0 items) |
| PASS | Lookup | Train Categories & Counts | `GET /lookup/trains/categories` | 200 | 462.4 | Array (5 items) |
| PASS | Lookup | Train Speed Types | `GET /lookup/trains/types` | 200 | 1605.8 | Array (23 items) |
| FAIL | Lookup | NTES Tracked Trains | `GET /lookup/trains/ntes` | 429 | 453.3 | API Error: {'code': 'TOO_MANY_REQUESTS', 'message': 'Rate limit exceeded. Maximum 10 requests per minute.'} |
| PASS | Lookup | NTES Tracked Stations | `GET /lookup/stations/ntes` | 200 | 1885.8 | Dict: [AA, AABH, AADR] |
| PASS | Lookup | Compressed Stations Stream | `GET /lookup/stations/compressed` | 200 | 1364.1 | Val: AA|Ataria
AABH|Ambika Bhawani  |
| PASS | Lookup | Compressed Trains Stream | `GET /lookup/trains/compressed` | 200 | 1385.2 | Val: 10103|Mandovi Express|CSMT|MAO |
| PASS | Lookup | Compressed PRS Trains | `GET /lookup/trains/prs/compressed` | 200 | 647.9 | Val: 10103|Mandovi Express|CSMT|MAO |
| PASS | Suburban | Suburban Local Trains | `GET /lookup/trains/local` | 200 | 946.7 | Dict: [90001, 90002, 90003] |
| PASS | Suburban | Local Train Cities Directory | `GET /lookup/trains/local/cities` | 200 | 4082.7 | Array (4 items) |
| PASS | PNR | 10-Digit PNR Status | `GET /pnr/1234567890` | 404 | 1610.5 | Err: PRS:PNR_FLUSHED |
| PASS | PNR | PNR Confirmation Prediction | `GET /pnr/1234567890/prediction` | 404 | 769.7 | Err: API:DATA_NOT_AVAILABLE |
| FAIL | PNR | PNR Cancellation & Refund | `GET /pnr/1234567890/refund` | 0 | 21070.3 | Request timed out after 20s |
| PASS | Legacy | Legacy All Stations KVs | `GET /legacy/stations/all-kvs` | 200 | 1262.5 | Array (10148 items) |
| PASS | Legacy | Legacy All Trains KVs | `GET /legacy/trains/all-kvs` | 200 | 1406.3 | Array (13429 items) |
| PASS | Legacy | Legacy Trains Between | `GET /legacy/trains/between` | 200 | 1476.4 | Dict: [fromStation, toStation, totalTrains] |
| FAIL | Legacy | Shipping: Find Trains | `GET /legacy/modules/shipping/find-trains` | 400 | 1902.8 | API Error: {'code': 'VALIDATION_ERROR', 'message': 'Missing required parameters: source, lat, lng'} |
| PASS | Legacy | Legacy Live Map Snapshot | `GET /legacy/trains/live-map` | 200 | 1155.6 | Array (2647 items) |
| PASS | Legacy | Legacy Train Details | `GET /legacy/trains/12952` | 200 | 1741.2 | Dict: [train, route, metadata] |