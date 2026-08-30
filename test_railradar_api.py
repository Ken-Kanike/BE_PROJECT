#!/usr/bin/env python3
"""
================================================================================
 RailRadar API Comprehensive Test & Validation Suite
 Documentation: https://railradar.in/docs
 Base URL: https://api.railradar.in/v1
================================================================================
 This script validates all RailRadar REST endpoints, payload envelopes,
 authentication methods (Bearer token and X-API-Key), error handling, rate limiting,
 and response latencies.

 Categories tested:
   1. Authentication & Security (Bearer, X-API-Key, Invalid Key handling)
   2. Trains (Timetable, Live Status, Route GIS GeoJSON, Coaches, Coach Position,
              Seat Availability, Fare Calculator, Trains Between Stations)
   3. Stations (Station Timetable Board, Live Arrivals & Departures)
   4. Lookup & Search (Station Autocomplete, Train Autocomplete, Station/Train
                       Directories, PRS, Filtering, Categories, Speed Types,
                       NTES Tracked, Compressed Streams)
   5. Suburban / Local Trains (Suburban Local Trains, City Networks)
   6. PNR Operations (Status, Confirmation Prediction, Refund Calculation)
   7. Legacy Feeds (KV stores, Legacy Between, Shipping, Live Map, Legacy Details)
================================================================================
"""

import argparse
import datetime
import json
import os
import sys
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

try:
    import requests
except ImportError:
    print("[ERROR] 'requests' library is not installed. Run: pip install requests")
    sys.exit(1)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # Fallback to reading .env manually if python-dotenv is absent
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip("'\""))


# Terminal styling constants
class Style:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"
    
    # Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    
    # Bright colors
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"
    
    # Background colors
    BG_GREEN = "\033[42m"
    BG_RED = "\033[41m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"


# Enable UTF-8 encoding on standard output for Windows
if sys.platform == "win32":
    os.system("color")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


@dataclass
class TestResult:
    category: str
    name: str
    endpoint: str
    method: str
    status_code: int
    success: bool
    latency_ms: float
    trace_id: Optional[str] = None
    envelope_valid: bool = False
    data_summary: str = ""
    error_message: Optional[str] = None
    response_sample: Optional[Any] = None
    expected_status: int = 200


class RailRadarTester:
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.railradar.in/v1",
        timeout: int = 20,
        verbose: bool = False,
        sample_train: str = "12952",       # Mumbai Rajdhani Express
        sample_station: str = "NDLS",     # New Delhi
        sample_dest: str = "MMCT",        # Mumbai Central
        sample_pnr: str = "1234567890",   # 10-digit PNR for validation
        delay: float = 0.0,               # Delay between requests in seconds
        auto_retry_rate_limit: bool = True,# Auto-wait and retry on 429 Too Many Requests
    ):
        self.api_key = api_key.strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.verbose = verbose
        self.sample_train = sample_train
        self.sample_station = sample_station
        self.sample_dest = sample_dest
        self.sample_pnr = sample_pnr
        self.delay = delay
        self.auto_retry_rate_limit = auto_retry_rate_limit
        self.results: List[TestResult] = []

    def get_auth_headers(self, auth_mode: str = "bearer") -> Dict[str, str]:
        headers = {
            "Accept": "application/json",
            "User-Agent": "RailRadar-API-TestSuite/1.0",
        }
        if auth_mode == "bearer":
            headers["Authorization"] = f"Bearer {self.api_key}"
        elif auth_mode == "header":
            headers["x-api-key"] = self.api_key
        elif auth_mode == "invalid":
            headers["Authorization"] = "Bearer invalid_api_key_test_12345"
        return headers

    def _execute_test(
        self,
        category: str,
        name: str,
        path: str,
        method: str = "GET",
        params: Optional[Dict[str, Any]] = None,
        auth_mode: str = "bearer",
        expected_status: int = 200,
        allow_error_response: bool = False,
    ) -> TestResult:
        if self.delay > 0:
            time.sleep(self.delay)

        url = f"{self.base_url}{path}"
        headers = self.get_auth_headers(auth_mode)
        
        max_retries = 3 if self.auto_retry_rate_limit else 1
        res = None

        for attempt in range(1, max_retries + 1):
            start_time = time.perf_counter()
            try:
                response = requests.request(
                    method=method,
                    url=url,
                    headers=headers,
                    params=params,
                    timeout=self.timeout,
                )
                latency_ms = (time.perf_counter() - start_time) * 1000.0
                status_code = response.status_code

                # Check if rate limit (429) was hit and we should retry
                if status_code == 429 and self.auto_retry_rate_limit and attempt < max_retries:
                    retry_wait = 6.5 * attempt
                    print(f"        {Style.YELLOW}[RATE LIMIT 429] Waiting {retry_wait:.1f}s before retry {attempt}/{max_retries - 1}...{Style.RESET}", flush=True)
                    time.sleep(retry_wait)
                    continue

                trace_id = None
                envelope_valid = False
                data_summary = ""
                error_message = None
                response_json = None

                # Attempt JSON parse
                try:
                    response_json = response.json()
                    if isinstance(response_json, dict):
                        has_success_field = "success" in response_json
                        trace_id = response_json.get("meta", {}).get("traceId") or response.headers.get("x-trace-id")
                        
                        if has_success_field:
                            envelope_valid = True
                            data_payload = response_json.get("data")
                            if data_payload is not None:
                                if isinstance(data_payload, list):
                                    data_summary = f"Array ({len(data_payload)} items)"
                                elif isinstance(data_payload, dict):
                                    keys_preview = ", ".join(list(data_payload.keys())[:3])
                                    data_summary = f"Dict: [{keys_preview}]"
                                else:
                                    data_summary = f"Val: {str(data_payload)[:30]}"
                            elif "error" in response_json:
                                err_info = response_json.get("error")
                                if isinstance(err_info, dict):
                                    data_summary = f"Err: {err_info.get('code', 'ERROR')}"
                                else:
                                    data_summary = f"Err: {str(err_info)[:30]}"
                        else:
                            data_summary = f"JSON ({len(response_json)} keys)"
                    elif isinstance(response_json, list):
                        data_summary = f"Array ({len(response_json)} items)"
                except Exception:
                    data_summary = f"Raw ({len(response.text)} bytes)"

                # Determine test outcome
                is_pass = False
                if expected_status == 401:
                    # Security test: ensure unauthorized keys receive 401 / 403
                    is_pass = status_code in (401, 403)
                elif allow_error_response:
                    # Endpoints like arbitrary PNR enquiries where 404/400 with valid schema is valid behavior
                    is_pass = status_code in (200, 404, 400) and (response_json is not None)
                else:
                    is_pass = (status_code == expected_status) and (
                        response_json.get("success", True) if isinstance(response_json, dict) else True
                    )

                if not is_pass and not error_message:
                    if response_json and isinstance(response_json, dict) and "error" in response_json:
                        error_message = f"API Error: {response_json['error']}"
                    else:
                        error_message = f"HTTP {status_code} (Expected {expected_status})"

                res = TestResult(
                    category=category,
                    name=name,
                    endpoint=path,
                    method=method,
                    status_code=status_code,
                    success=is_pass,
                    latency_ms=latency_ms,
                    trace_id=trace_id,
                    envelope_valid=envelope_valid,
                    data_summary=data_summary,
                    error_message=error_message,
                    response_sample=response_json,
                    expected_status=expected_status,
                )
                break

            except requests.exceptions.Timeout:
                latency_ms = (time.perf_counter() - start_time) * 1000.0
                if attempt < max_retries and self.auto_retry_rate_limit:
                    print(f"        {Style.YELLOW}[TIMEOUT] Retrying attempt {attempt}/{max_retries - 1}...{Style.RESET}", flush=True)
                    time.sleep(3.0)
                    continue
                res = TestResult(
                    category=category,
                    name=name,
                    endpoint=path,
                    method=method,
                    status_code=0,
                    success=False,
                    latency_ms=latency_ms,
                    error_message=f"Request timed out after {self.timeout}s",
                    expected_status=expected_status,
                )
                break
            except Exception as exc:
                latency_ms = (time.perf_counter() - start_time) * 1000.0
                res = TestResult(
                    category=category,
                    name=name,
                    endpoint=path,
                    method=method,
                    status_code=0,
                    success=False,
                    latency_ms=latency_ms,
                    error_message=str(exc),
                    expected_status=expected_status,
                )
                break

        self.results.append(res)
        self._print_result_row(res)
        return res

    def _print_result_row(self, r: TestResult):
        if r.success:
            status_badge = f"{Style.BRIGHT_GREEN}[PASS]{Style.RESET}"
            code_str = f"{Style.GREEN}{r.status_code:>3}{Style.RESET}"
        else:
            status_badge = f"{Style.BRIGHT_RED}[FAIL]{Style.RESET}"
            code_str = f"{Style.RED}{r.status_code:>3}{Style.RESET}"

        # Latency coloring
        if r.latency_ms < 200:
            lat_str = f"{Style.BRIGHT_GREEN}{r.latency_ms:6.1f}ms{Style.RESET}"
        elif r.latency_ms < 800:
            lat_str = f"{Style.YELLOW}{r.latency_ms:6.1f}ms{Style.RESET}"
        else:
            lat_str = f"{Style.RED}{r.latency_ms:6.1f}ms{Style.RESET}"

        endpoint_fmt = f"{r.method:<3} {r.endpoint}"
        if len(endpoint_fmt) > 42:
            endpoint_fmt = endpoint_fmt[:39] + "..."

        print(
            f"  {status_badge} {r.name:<28} "
            f"| {Style.DIM}{endpoint_fmt:<42}{Style.RESET} "
            f"| {code_str} "
            f"| {lat_str} "
            f"| {Style.DIM}{r.data_summary[:26]}{Style.RESET}",
            flush=True
        )

        if not r.success and r.error_message:
            print(f"        {Style.BRIGHT_RED}-> Reason: {r.error_message}{Style.RESET}", flush=True)

        if self.verbose and r.response_sample:
            sample_dump = json.dumps(r.response_sample, indent=2)
            lines = sample_dump.splitlines()
            preview = "\n".join("          " + l for l in lines[:10])
            if len(lines) > 10:
                preview += f"\n          {Style.DIM}... ({len(lines)-10} more lines omitted){Style.RESET}"
            print(f"{Style.CYAN}{preview}{Style.RESET}", flush=True)

    def _print_category_header(self, title: str, icon: str = "[*]"):
        print(f"\n{Style.BOLD}{Style.BRIGHT_CYAN}{icon} {title.upper()}{Style.RESET}", flush=True)
        print(f"{Style.DIM}{'-' * 115}{Style.RESET}", flush=True)

    # =========================================================================
    # Test Categories
    # =========================================================================

    def test_authentication(self):
        self._print_category_header("1. Authentication & Security Tests", icon="[1]")
        
        # 1. Bearer Token Authentication
        self._execute_test(
            category="Authentication",
            name="Bearer Token Auth",
            path="/lookup/search/stations",
            params={"q": "NDLS"},
            auth_mode="bearer",
            expected_status=200,
        )

        # 2. X-API-Key Header Authentication
        self._execute_test(
            category="Authentication",
            name="X-API-Key Header Auth",
            path="/lookup/search/stations",
            params={"q": "NDLS"},
            auth_mode="header",
            expected_status=200,
        )

        # 3. Invalid Key Rejection (401 Unauthorized negative test)
        self._execute_test(
            category="Authentication",
            name="Invalid Key Rejection",
            path="/lookup/search/stations",
            params={"q": "NDLS"},
            auth_mode="invalid",
            expected_status=401,
        )

    def test_trains_endpoints(self):
        self._print_category_header("2. Train Information & Live Operations", icon="[2]")
        
        # 1. Train Timetable & Schedule
        self._execute_test(
            category="Trains",
            name="Train Timetable & Details",
            path=f"/trains/{self.sample_train}",
        )

        # 2. Train Details (haltsOnly filter)
        self._execute_test(
            category="Trains",
            name="Train Halts Only",
            path=f"/trains/{self.sample_train}",
            params={"haltsOnly": "true"},
        )

        # 3. Live Train Running Status
        self._execute_test(
            category="Trains",
            name="Live Running Status",
            path=f"/trains/{self.sample_train}/live",
        )

        # 4. Route Track Geometry (GIS GeoJSON)
        self._execute_test(
            category="Trains",
            name="Route Track Geometry (GIS)",
            path=f"/trains/{self.sample_train}/route",
            params={"format": "geojson"},
        )

        # 5. Coach Composition & Layout
        self._execute_test(
            category="Trains",
            name="Coach Composition & Layout",
            path=f"/trains/{self.sample_train}/coaches",
        )

        # 6. Station Platform Coach Position
        self._execute_test(
            category="Trains",
            name="Station Coach Position",
            path=f"/trains/{self.sample_train}/coaches/{self.sample_station}",
        )

        # 7. Seat Availability Forecast
        future_date = (datetime.date.today() + datetime.timedelta(days=7)).strftime("%Y-%m-%d")
        self._execute_test(
            category="Trains",
            name="Seat Availability Forecast",
            path=f"/trains/{self.sample_train}/seats",
            params={
                "journeyDate": future_date,
                "from": self.sample_station,
                "to": self.sample_dest,
                "class": "3A",
                "quota": "GN",
            },
        )

        # 8. Train Fare Calculator (with classCode)
        self._execute_test(
            category="Trains",
            name="Train Fare Calculator",
            path=f"/trains/{self.sample_train}/fare",
            params={
                "from": self.sample_station,
                "to": self.sample_dest,
                "journeyDate": future_date,
                "classCode": "3A",
            },
        )

        # 9. Trains Between Stations
        self._execute_test(
            category="Trains",
            name="Trains Between Stations",
            path=f"/trains/between/{self.sample_station}/{self.sample_dest}",
            params={"date": future_date},
        )

    def test_station_endpoints(self):
        self._print_category_header("3. Station Operations & Departure Boards", icon="[3]")

        # 1. Station Timetable Board
        self._execute_test(
            category="Stations",
            name="Station Timetable Board",
            path=f"/stations/{self.sample_station}/trains",
        )

        # 2. Station Live Arrivals & Departures (Next 4 hours)
        self._execute_test(
            category="Stations",
            name="Live Arrivals & Departures",
            path=f"/stations/{self.sample_station}/live",
            params={"hours": "4"},
        )

    def test_lookup_and_search_endpoints(self):
        self._print_category_header("4. Lookup, Directory & High-Speed Search (<1ms)", icon="[4]")

        # 1. Station Autocomplete Search
        self._execute_test(
            category="Lookup",
            name="Station Autocomplete (<1ms)",
            path="/lookup/search/stations",
            params={"q": "NDLS"},
        )

        # 2. Train Autocomplete Search
        self._execute_test(
            category="Lookup",
            name="Train Autocomplete (<1ms)",
            path="/lookup/search/trains",
            params={"q": "Rajdhani"},
        )

        # 3. Station Directory Lookup
        self._execute_test(
            category="Lookup",
            name="Station Directory",
            path="/lookup/stations",
        )

        # 4. Train Directory Lookup
        self._execute_test(
            category="Lookup",
            name="Train Directory",
            path="/lookup/trains",
        )

        # 5. PRS Reserved Trains
        self._execute_test(
            category="Lookup",
            name="PRS Reserved Trains",
            path="/lookup/trains/prs",
        )

        # 6. Filter Trains by Category
        self._execute_test(
            category="Lookup",
            name="Filter Trains by Type",
            path="/lookup/trains/filter",
            params={"category": "Superfast"},
        )

        # 7. Train Categories & Counts
        self._execute_test(
            category="Lookup",
            name="Train Categories & Counts",
            path="/lookup/trains/categories",
        )

        # 8. Train Speed Types
        self._execute_test(
            category="Lookup",
            name="Train Speed Types",
            path="/lookup/trains/types",
        )

        # 9. NTES Tracked Trains
        self._execute_test(
            category="Lookup",
            name="NTES Tracked Trains",
            path="/lookup/trains/ntes",
        )

        # 10. NTES Tracked Stations
        self._execute_test(
            category="Lookup",
            name="NTES Tracked Stations",
            path="/lookup/stations/ntes",
        )

        # 11. Compressed Stations Stream
        self._execute_test(
            category="Lookup",
            name="Compressed Stations Stream",
            path="/lookup/stations/compressed",
        )

        # 12. Compressed Trains Stream
        self._execute_test(
            category="Lookup",
            name="Compressed Trains Stream",
            path="/lookup/trains/compressed",
        )

        # 13. Compressed PRS Trains Stream
        self._execute_test(
            category="Lookup",
            name="Compressed PRS Trains",
            path="/lookup/trains/prs/compressed",
        )

    def test_suburban_local_trains(self):
        self._print_category_header("5. Suburban & Local Train Networks", icon="[5]")

        # 1. Suburban Local Trains (e.g. Mumbai)
        self._execute_test(
            category="Suburban",
            name="Suburban Local Trains",
            path="/lookup/trains/local",
            params={"city": "Mumbai"},
        )

        # 2. Local Train Cities Directory
        self._execute_test(
            category="Suburban",
            name="Local Train Cities Directory",
            path="/lookup/trains/local/cities",
        )

    def test_pnr_endpoints(self):
        self._print_category_header("6. PNR Enquiry & Passenger Services", icon="[6]")

        # 1. 10-Digit PNR Status
        self._execute_test(
            category="PNR",
            name="10-Digit PNR Status",
            path=f"/pnr/{self.sample_pnr}",
            allow_error_response=True,
        )

        # 2. PNR Confirmation Prediction
        self._execute_test(
            category="PNR",
            name="PNR Confirmation Prediction",
            path=f"/pnr/{self.sample_pnr}/prediction",
            allow_error_response=True,
        )

        # 3. PNR Cancellation & Refund
        self._execute_test(
            category="PNR",
            name="PNR Cancellation & Refund",
            path=f"/pnr/{self.sample_pnr}/refund",
            allow_error_response=True,
        )

    def test_legacy_feeds(self):
        self._print_category_header("7. Legacy Feeds & Compatibility APIs", icon="[7]")

        # 1. Legacy All Stations KVs
        self._execute_test(
            category="Legacy",
            name="Legacy All Stations KVs",
            path="/legacy/stations/all-kvs",
        )

        # 2. Legacy All Trains KVs
        self._execute_test(
            category="Legacy",
            name="Legacy All Trains KVs",
            path="/legacy/trains/all-kvs",
        )

        # 3. Legacy Trains Between
        self._execute_test(
            category="Legacy",
            name="Legacy Trains Between",
            path="/legacy/trains/between",
            params={"from": self.sample_station, "to": self.sample_dest},
        )

        # 4. Legacy Shipping: Find Trains
        self._execute_test(
            category="Legacy",
            name="Shipping: Find Trains",
            path="/legacy/modules/shipping/find-trains",
            params={"source": self.sample_station, "lat": 28.6139, "lng": 77.2090},
        )

        # 5. Legacy Live Map Snapshot
        self._execute_test(
            category="Legacy",
            name="Legacy Live Map Snapshot",
            path="/legacy/trains/live-map",
        )

        # 6. Legacy Train Details
        self._execute_test(
            category="Legacy",
            name="Legacy Train Details",
            path=f"/legacy/trains/{self.sample_train}",
            params={"dataType": "full"},
        )

    # =========================================================================
    # Suite Execution & Reporting
    # =========================================================================

    def run_all(self, selected_categories: Optional[List[str]] = None):
        print(f"\n{Style.BOLD}{Style.BRIGHT_WHITE}================================================================================{Style.RESET}", flush=True)
        print(f"{Style.BOLD}{Style.BRIGHT_WHITE}              RailRadar API Comprehensive Test & Validation Suite               {Style.RESET}", flush=True)
        print(f"{Style.BOLD}{Style.BRIGHT_WHITE}================================================================================{Style.RESET}", flush=True)
        print(f"  {Style.BOLD}Target Base URL:{Style.RESET} {self.base_url}", flush=True)
        print(f"  {Style.BOLD}API Key in Use :{Style.RESET} {self.api_key[:6]}...{self.api_key[-4:] if len(self.api_key) > 10 else ''}", flush=True)
        print(f"  {Style.BOLD}Test Samples   :{Style.RESET} Train: {self.sample_train} | Station: {self.sample_station} -> {self.sample_dest}", flush=True)
        print(f"  {Style.BOLD}Rate Limit Mode:{Style.RESET} {'Auto-Retry & Backoff Enabled' if self.auto_retry_rate_limit else 'Direct (No Auto-Retry)'}", flush=True)
        print(f"  {Style.BOLD}Timestamp      :{Style.RESET} {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", flush=True)
        print(f"{Style.DIM}{'-' * 115}{Style.RESET}", flush=True)
        print(
            f"  {'STATUS':<6} {'TEST NAME':<28} "
            f"| {'ENDPOINT':<42} "
            f"| {'HTTP':>3} "
            f"| {'LATENCY':>8} "
            f"| {'PAYLOAD SUMMARY'}",
            flush=True
        )
        print(f"{Style.DIM}{'-' * 115}{Style.RESET}", flush=True)

        categories_map = {
            "auth": self.test_authentication,
            "trains": self.test_trains_endpoints,
            "stations": self.test_station_endpoints,
            "lookup": self.test_lookup_and_search_endpoints,
            "suburban": self.test_suburban_local_trains,
            "pnr": self.test_pnr_endpoints,
            "legacy": self.test_legacy_feeds,
        }

        start_all = time.perf_counter()

        if selected_categories:
            for cat in selected_categories:
                cat_lower = cat.lower()
                if cat_lower in categories_map:
                    categories_map[cat_lower]()
                else:
                    print(f"[WARN] Unknown category: {cat}", flush=True)
        else:
            for test_func in categories_map.values():
                test_func()

        total_duration = time.perf_counter() - start_all
        self._print_summary(total_duration)

    def _print_summary(self, total_duration: float):
        total = len(self.results)
        passed = sum(1 for r in self.results if r.success)
        failed = total - passed
        pass_rate = (passed / total * 100.0) if total > 0 else 0.0

        latencies = [r.latency_ms for r in self.results if r.status_code > 0]
        avg_lat = sum(latencies) / len(latencies) if latencies else 0.0
        min_lat = min(latencies) if latencies else 0.0
        max_lat = max(latencies) if latencies else 0.0

        print(f"\n{Style.BOLD}{Style.BRIGHT_WHITE}================================================================================{Style.RESET}", flush=True)
        print(f"{Style.BOLD}{Style.BRIGHT_WHITE}                              TEST SUITE SUMMARY                                {Style.RESET}", flush=True)
        print(f"{Style.BOLD}{Style.BRIGHT_WHITE}================================================================================{Style.RESET}", flush=True)
        
        # Summary Box
        print(f"  {Style.BOLD}Total Endpoints Tested :{Style.RESET} {total}", flush=True)
        print(f"  {Style.BOLD}Passed Tests           :{Style.RESET} {Style.BRIGHT_GREEN}{passed}{Style.RESET}", flush=True)
        print(f"  {Style.BOLD}Failed Tests           :{Style.RESET} {Style.BRIGHT_RED if failed > 0 else Style.GREEN}{failed}{Style.RESET}", flush=True)
        print(f"  {Style.BOLD}Overall Pass Rate      :{Style.RESET} {Style.BRIGHT_GREEN if pass_rate >= 90 else Style.YELLOW}{pass_rate:.1f}%{Style.RESET}", flush=True)
        print(f"  {Style.BOLD}Average Latency        :{Style.RESET} {avg_lat:.1f} ms (Min: {min_lat:.1f}ms, Max: {max_lat:.1f}ms)", flush=True)
        print(f"  {Style.BOLD}Total Suite Time       :{Style.RESET} {total_duration:.2f} s", flush=True)
        print(f"{Style.DIM}{'-' * 115}{Style.RESET}", flush=True)

        if failed == 0:
            print(f"\n  {Style.BG_GREEN}{Style.BLACK}{Style.BOLD}  [PASS] ALL RAILRADAR ENDPOINT TESTS PASSED SUCCESSFULLY!  {Style.RESET}\n", flush=True)
        else:
            print(f"\n  {Style.BG_RED}{Style.WHITE}{Style.BOLD}  [FAIL] {failed} TEST(S) FAILED. REVIEW DETAILS ABOVE.  {Style.RESET}\n", flush=True)

    def export_json(self, output_path: str):
        report = {
            "timestamp": datetime.datetime.now().isoformat(),
            "base_url": self.base_url,
            "total": len(self.results),
            "passed": sum(1 for r in self.results if r.success),
            "failed": sum(1 for r in self.results if not r.success),
            "results": [
                {
                    "category": r.category,
                    "name": r.name,
                    "endpoint": r.endpoint,
                    "method": r.method,
                    "status_code": r.status_code,
                    "success": r.success,
                    "latency_ms": round(r.latency_ms, 2),
                    "trace_id": r.trace_id,
                    "envelope_valid": r.envelope_valid,
                    "data_summary": r.data_summary,
                    "error_message": r.error_message,
                }
                for r in self.results
            ],
        }
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"  {Style.CYAN}[*] JSON report exported to: {output_path}{Style.RESET}", flush=True)

    def export_markdown(self, output_path: str):
        passed = sum(1 for r in self.results if r.success)
        total = len(self.results)
        rate = (passed / total * 100) if total else 0
        latencies = [r.latency_ms for r in self.results if r.status_code > 0]
        avg_lat = sum(latencies) / len(latencies) if latencies else 0.0

        md = []
        md.append("# RailRadar API Comprehensive Test Report\n")
        md.append(f"- **Generated:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        md.append(f"- **Base URL:** `{self.base_url}`")
        md.append(f"- **Total Tests:** {total}")
        md.append(f"- **Passed:** {passed} ({rate:.1f}%)")
        md.append(f"- **Average Latency:** {avg_lat:.1f} ms\n")
        md.append("| Status | Category | Test Name | Endpoint | Status Code | Latency (ms) | Notes |")
        md.append("|---|---|---|---|---|---|---|")
        for r in self.results:
            icon = "PASS" if r.success else "FAIL"
            err = r.error_message or r.data_summary
            md.append(
                f"| {icon} | {r.category} | {r.name} | `{r.method} {r.endpoint}` | {r.status_code} | {r.latency_ms:.1f} | {err} |"
            )
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(md))
        print(f"  {Style.CYAN}[*] Markdown report exported to: {output_path}{Style.RESET}", flush=True)


def main():
    parser = argparse.ArgumentParser(
        description="Comprehensive Test Suite for RailRadar API (https://railradar.in/docs)",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--api-key",
        "-k",
        type=str,
        default=os.getenv("RAIL_RADAR_API_KEY", ""),
        help="RailRadar API Key (defaults to RAIL_RADAR_API_KEY in .env)",
    )
    parser.add_argument(
        "--base-url",
        "-u",
        type=str,
        default="https://api.railradar.in/v1",
        help="Base URL for RailRadar API (default: https://api.railradar.in/v1)",
    )
    parser.add_argument(
        "--category",
        "-c",
        action="append",
        choices=["auth", "trains", "stations", "lookup", "suburban", "pnr", "legacy"],
        help="Specific test category to run (can be specified multiple times, e.g. -c auth -c trains)",
    )
    parser.add_argument(
        "--train",
        type=str,
        default="12952",
        help="Sample train number to use in tests (default: 12952)",
    )
    parser.add_argument(
        "--station",
        type=str,
        default="NDLS",
        help="Sample station code to use in tests (default: NDLS)",
    )
    parser.add_argument(
        "--dest",
        type=str,
        default="MMCT",
        help="Sample destination station code (default: MMCT)",
    )
    parser.add_argument(
        "--pnr",
        type=str,
        default="1234567890",
        help="Sample 10-digit PNR for validation (default: 1234567890)",
    )
    parser.add_argument(
        "--delay",
        "-d",
        type=float,
        default=0.0,
        help="Delay in seconds between requests to avoid rate limits (e.g., 6.0 for 10 req/min)",
    )
    parser.add_argument(
        "--no-retry",
        action="store_true",
        help="Disable automatic backoff & retry when hitting 429 Too Many Requests",
    )
    parser.add_argument(
        "--timeout",
        "-t",
        type=int,
        default=20,
        help="HTTP request timeout in seconds (default: 20)",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Print detailed response JSON previews",
    )
    parser.add_argument(
        "--json-output",
        "-j",
        type=str,
        default=None,
        help="Path to export test results as JSON",
    )
    parser.add_argument(
        "--md-output",
        "-m",
        type=str,
        default=None,
        help="Path to export test results as Markdown",
    )

    args = parser.parse_args()

    if not args.api_key:
        print(f"\n{Style.BRIGHT_RED}[ERROR] RailRadar API Key is required!{Style.RESET}")
        print("Please set RAIL_RADAR_API_KEY in your .env file or pass it with --api-key <key>\n")
        sys.exit(1)

    tester = RailRadarTester(
        api_key=args.api_key,
        base_url=args.base_url,
        timeout=args.timeout,
        verbose=args.verbose,
        sample_train=args.train,
        sample_station=args.station,
        sample_dest=args.dest,
        sample_pnr=args.pnr,
        delay=args.delay,
        auto_retry_rate_limit=not args.no_retry,
    )

    tester.run_all(selected_categories=args.category)

    if args.json_output:
        tester.export_json(args.json_output)
    if args.md_output:
        tester.export_markdown(args.md_output)

    # Return exit code based on failures
    failed_count = sum(1 for r in tester.results if not r.success)
    sys.exit(1 if failed_count > 0 else 0)


if __name__ == "__main__":
    main()
