"""Connectivity and basic HTTP checks."""

from __future__ import annotations

import socket
from urllib.parse import urlparse

import httpx

from .models import CheckCategory, CheckResult, CheckStatus, SiteReport


async def check_connectivity(url: str, timeout: float = 10.0) -> SiteReport:
    """Perform basic connectivity check and populate initial report data."""
    parsed = urlparse(url)
    hostname = parsed.hostname or ""
    scheme = parsed.scheme or "https"
    check_url = f"{scheme}://{hostname}{parsed.path or '/'}"

    report = SiteReport(url=url, hostname=hostname)

    # DNS resolution
    try:
        ip = socket.gethostbyname(hostname)
        report.ip_address = ip
    except socket.gaierror as e:
        report.add_result(CheckResult(
            name="DNS Resolution",
            category=CheckCategory.CONNECTIVITY,
            status=CheckStatus.FAIL,
            message=f"DNS resolution failed: {e}",
            severity=4,
        ))
        return report

    report.add_result(CheckResult(
        name="DNS Resolution",
        category=CheckCategory.CONNECTIVITY,
        status=CheckStatus.PASS,
        message=f"Resolved to {ip}",
        details={"ip": ip},
    ))

    # HTTP request
    try:
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=timeout,
            verify=False,
            headers={
                "User-Agent": "WebPulse/1.0.0 (Website Health Checker)",
            },
        ) as client:
            resp = await client.get(check_url)
            report.http_status_code = resp.status_code
            report.response_time_ms = resp.elapsed.total_seconds() * 1000

            # Status code check
            if 200 <= resp.status_code < 300:
                report.add_result(CheckResult(
                    name="HTTP Status",
                    category=CheckCategory.CONNECTIVITY,
                    status=CheckStatus.PASS,
                    message=f"HTTP {resp.status_code} {resp.reason_phrase}",
                    details={"status_code": resp.status_code},
                ))
            elif 300 <= resp.status_code < 400:
                report.add_result(CheckResult(
                    name="HTTP Status",
                    category=CheckCategory.CONNECTIVITY,
                    status=CheckStatus.WARN,
                    message=f"Redirect chain ended at HTTP {resp.status_code}",
                    details={"status_code": resp.status_code},
                    severity=1,
                ))
            else:
                report.add_result(CheckResult(
                    name="HTTP Status",
                    category=CheckCategory.CONNECTIVITY,
                    status=CheckStatus.FAIL,
                    message=f"HTTP {resp.status_code} {resp.reason_phrase}",
                    details={"status_code": resp.status_code},
                    severity=3,
                ))

            # Response time check
            rt = report.response_time_ms
            if rt < 500:
                rt_status = CheckStatus.PASS
                rt_msg = f"Response time: {rt:.0f}ms (excellent)"
            elif rt < 1500:
                rt_status = CheckStatus.WARN
                rt_msg = f"Response time: {rt:.0f}ms (moderate)"
            elif rt < 3000:
                rt_status = CheckStatus.WARN
                rt_msg = f"Response time: {rt:.0f}ms (slow)"
                severity = 2
            else:
                rt_status = CheckStatus.FAIL
                rt_msg = f"Response time: {rt:.0f}ms (very slow)"
                severity = 3

            report.add_result(CheckResult(
                name="Response Time",
                category=CheckCategory.PERFORMANCE,
                status=rt_status,
                message=rt_msg,
                details={"response_time_ms": round(rt, 1)},
                severity=severity if rt >= 1500 else 0,
            ))

            # Store response headers for other checks
            report._response_headers = dict(resp.headers)  # type: ignore
            report._response_text = resp.text[:50000]  # type: ignore

    except httpx.TimeoutException:
        report.add_result(CheckResult(
            name="HTTP Connection",
            category=CheckCategory.CONNECTIVITY,
            status=CheckStatus.FAIL,
            message=f"Connection timed out after {timeout}s",
            severity=4,
        ))
    except httpx.ConnectError as e:
        report.add_result(CheckResult(
            name="HTTP Connection",
            category=CheckCategory.CONNECTIVITY,
            status=CheckStatus.FAIL,
            message=f"Connection failed: {e}",
            severity=4,
        ))
    except Exception as e:
        report.add_result(CheckResult(
            name="HTTP Connection",
            category=CheckCategory.CONNECTIVITY,
            status=CheckStatus.ERROR,
            message=f"Unexpected error: {e}",
            severity=4,
        ))

    return report
