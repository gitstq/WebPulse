"""Performance checks."""

from __future__ import annotations

import re
from urllib.parse import urlparse

from .models import CheckCategory, CheckResult, CheckStatus, SiteReport


def check_performance(report: SiteReport) -> None:
    """Check performance-related metrics."""
    html = getattr(report, "_response_text", "")
    headers = getattr(report, "_response_headers", {})

    if not html and not headers:
        report.add_result(CheckResult(
            name="Performance Check",
            category=CheckCategory.PERFORMANCE,
            status=CheckStatus.SKIP,
            message="No response data available for performance analysis",
        ))
        return

    # Content-Encoding (gzip/brotli)
    encoding = headers.get("content-encoding", "")
    if encoding:
        encodings = [e.strip() for e in encoding.split(",")]
        if any(e in encodings for e in ("br", "gzip", "deflate", "zstd")):
            report.add_result(CheckResult(
                name="Content Compression",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.PASS,
                message=f"Compression enabled: {encoding}",
                details={"encoding": encoding},
            ))
        else:
            report.add_result(CheckResult(
                name="Content Compression",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.WARN,
                message=f"Unknown compression: {encoding}",
                severity=1,
            ))
    else:
        content_type = headers.get("content-type", "")
        if "text" in content_type or "javascript" in content_type or "json" in content_type:
            report.add_result(CheckResult(
                name="Content Compression",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.FAIL,
                message="No content compression (enable gzip/brotli for faster loading)",
                severity=2,
            ))

    # Cache-Control headers
    cache_control = headers.get("cache-control", "")
    if cache_control:
        if "max-age" in cache_control.lower():
            report.add_result(CheckResult(
                name="Cache Control",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.PASS,
                message=f"Caching configured: {cache_control[:80]}",
                details={"value": cache_control},
            ))
        elif "no-cache" in cache_control.lower() or "no-store" in cache_control.lower():
            report.add_result(CheckResult(
                name="Cache Control",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.WARN,
                message=f"Caching disabled: {cache_control[:80]}",
                details={"value": cache_control},
                severity=1,
            ))
        else:
            report.add_result(CheckResult(
                name="Cache Control",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.PASS,
                message=f"Cache-Control present: {cache_control[:80]}",
                details={"value": cache_control},
            ))
    else:
        etag = headers.get("etag", "")
        last_mod = headers.get("last-modified", "")
        if etag or last_mod:
            report.add_result(CheckResult(
                name="Cache Control",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.WARN,
                message=f"Cache-Control missing, but has {'ETag' if etag else 'Last-Modified'}",
                severity=1,
            ))
        else:
            report.add_result(CheckResult(
                name="Cache Control",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.WARN,
                message="No caching headers found (consider adding Cache-Control)",
                severity=1,
            ))

    # Page size estimation
    content_length = headers.get("content-length", "")
    if content_length:
        try:
            size_bytes = int(content_length)
            size_kb = size_bytes / 1024
            if size_kb < 100:
                report.add_result(CheckResult(
                    name="Page Size",
                    category=CheckCategory.PERFORMANCE,
                    status=CheckStatus.PASS,
                    message=f"Page size: {size_kb:.1f} KB (lightweight)",
                    details={"size_bytes": size_bytes, "size_kb": round(size_kb, 1)},
                ))
            elif size_kb < 500:
                report.add_result(CheckResult(
                    name="Page Size",
                    category=CheckCategory.PERFORMANCE,
                    status=CheckStatus.PASS,
                    message=f"Page size: {size_kb:.1f} KB (reasonable)",
                    details={"size_bytes": size_bytes, "size_kb": round(size_kb, 1)},
                ))
            elif size_kb < 1500:
                report.add_result(CheckResult(
                    name="Page Size",
                    category=CheckCategory.PERFORMANCE,
                    status=CheckStatus.WARN,
                    message=f"Page size: {size_kb:.1f} KB (consider optimizing)",
                    details={"size_bytes": size_bytes, "size_kb": round(size_kb, 1)},
                    severity=1,
                ))
            else:
                report.add_result(CheckResult(
                    name="Page Size",
                    category=CheckCategory.PERFORMANCE,
                    status=CheckStatus.WARN,
                    message=f"Page size: {size_kb:.1f} KB (heavy, consider optimization)",
                    details={"size_bytes": size_bytes, "size_kb": round(size_kb, 1)},
                    severity=2,
                ))
        except ValueError:
            pass

    # HTML size check
    if html:
        html_size_kb = len(html.encode("utf-8")) / 1024
        if html_size_kb > 100:
            report.add_result(CheckResult(
                name="HTML Size",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.WARN,
                message=f"HTML document size: {html_size_kb:.1f} KB (consider minification)",
                details={"size_kb": round(html_size_kb, 1)},
                severity=1,
            ))
        else:
            report.add_result(CheckResult(
                name="HTML Size",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.PASS,
                message=f"HTML document size: {html_size_kb:.1f} KB",
                details={"size_kb": round(html_size_kb, 1)},
            ))

    # Inline script/style check
    if html:
        inline_scripts = len(re.findall(r"<script[^>]*>(?!</script>)", html, re.IGNORECASE))
        inline_styles = len(re.findall(r"<style[^>]*>", html, re.IGNORECASE))
        if inline_scripts > 5 or inline_styles > 3:
            report.add_result(CheckResult(
                name="Inline Resources",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.WARN,
                message=f"Many inline resources ({inline_scripts} scripts, {inline_styles} styles) - consider externalizing",
                details={"scripts": inline_scripts, "styles": inline_styles},
                severity=1,
            ))
        else:
            report.add_result(CheckResult(
                name="Inline Resources",
                category=CheckCategory.PERFORMANCE,
                status=CheckStatus.PASS,
                message=f"Inline resources: {inline_scripts} scripts, {inline_styles} styles",
            ))

    # Keep-Alive / Connection
    connection = headers.get("connection", "")
    if connection and "keep-alive" in connection.lower():
        report.add_result(CheckResult(
            name="Connection Keep-Alive",
            category=CheckCategory.PERFORMANCE,
            status=CheckStatus.PASS,
            message="Keep-Alive connection enabled",
        ))
