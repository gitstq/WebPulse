"""Security header checks."""

from __future__ import annotations

from .models import CheckCategory, CheckResult, CheckStatus, SiteReport


# Security headers to check: (header_name, description, recommendation)
SECURITY_HEADERS = [
    ("strict-transport-security", "HSTS", "Enforce HTTPS with Strict-Transport-Security"),
    ("x-content-type-options", "X-Content-Type-Options", "Prevent MIME type sniffing"),
    ("x-frame-options", "X-Frame-Options", "Prevent clickjacking attacks"),
    ("x-xss-protection", "X-XSS-Protection", "Enable browser XSS filter"),
    ("content-security-policy", "Content-Security-Policy", "Control resource loading"),
    ("referrer-policy", "Referrer-Policy", "Control referrer information"),
    ("permissions-policy", "Permissions-Policy", "Control browser features"),
    ("x-powered-by", "X-Powered-By", "Server technology disclosure (should be absent)"),
]


def check_security_headers(report: SiteReport) -> None:
    """Check for important security headers."""
    headers = getattr(report, "_response_headers", {})
    if not headers:
        report.add_result(CheckResult(
            name="Security Headers",
            category=CheckCategory.SECURITY,
            status=CheckStatus.SKIP,
            message="No HTTP response headers available (connection may have failed)",
        ))
        return

    for header_name, display_name, description in SECURITY_HEADERS:
        value = headers.get(header_name.lower(), headers.get(header_name, None))

        # X-Powered-By is special: it should NOT be present
        if header_name.lower() == "x-powered-by":
            if value:
                report.add_result(CheckResult(
                    name=display_name,
                    category=CheckCategory.SECURITY,
                    status=CheckStatus.WARN,
                    message=f"Server technology exposed: {value}",
                    details={"value": value, "recommendation": "Remove this header"},
                    severity=1,
                ))
            else:
                report.add_result(CheckResult(
                    name=display_name,
                    category=CheckCategory.SECURITY,
                    status=CheckStatus.PASS,
                    message="Server technology not disclosed (good)",
                ))
            continue

        if value:
            # Check header value quality
            if header_name.lower() == "strict-transport-security":
                if "max-age=31536000" in value or "max-age=63072000" in value:
                    status = CheckStatus.PASS
                    msg = f"HSTS enabled with long max-age"
                elif "max-age" in value:
                    status = CheckStatus.WARN
                    msg = f"HSTS enabled but short max-age"
                else:
                    status = CheckStatus.WARN
                    msg = f"HSTS present but missing max-age"
                if "includesubdomains" in value.lower():
                    msg += " (includeSubDomains)"
            elif header_name.lower() == "x-frame-options":
                if value.upper() in ("DENY", "SAMEORIGIN"):
                    status = CheckStatus.PASS
                    msg = f"Clickjacking protection: {value}"
                else:
                    status = CheckStatus.WARN
                    msg = f"Weak frame policy: {value}"
            elif header_name.lower() == "x-content-type-options":
                if value.lower() == "nosniff":
                    status = CheckStatus.PASS
                    msg = "MIME sniffing prevented"
                else:
                    status = CheckStatus.WARN
                    msg = f"Unexpected value: {value}"
            elif header_name.lower() == "content-security-policy":
                if len(value) > 20:
                    status = CheckStatus.PASS
                    msg = f"CSP policy defined ({len(value)} chars)"
                else:
                    status = CheckStatus.WARN
                    msg = f"CSP policy seems too permissive"
            else:
                status = CheckStatus.PASS
                msg = f"Present: {value[:80]}{'...' if len(value) > 80 else ''}"

            report.add_result(CheckResult(
                name=display_name,
                category=CheckCategory.SECURITY,
                status=status,
                message=msg,
                details={"value": value},
            ))
        else:
            severity = 2 if header_name.lower() in (
                "strict-transport-security", "content-security-policy"
            ) else 1
            report.add_result(CheckResult(
                name=display_name,
                category=CheckCategory.SECURITY,
                status=CheckStatus.FAIL,
                message=f"Missing (recommended: {description})",
                severity=severity,
            ))

    # Check for HTTPS redirect (if original URL was HTTP)
    if report.url.startswith("http://"):
        report.add_result(CheckResult(
            name="HTTPS Redirect",
            category=CheckCategory.SECURITY,
            status=CheckStatus.WARN,
            message="Site accessed via HTTP (consider using HTTPS)",
            severity=2,
        ))
    elif report.url.startswith("https://"):
        report.add_result(CheckResult(
            name="HTTPS Enabled",
            category=CheckCategory.SECURITY,
            status=CheckStatus.PASS,
            message="Site uses HTTPS",
        ))

    # Check for mixed content indicators
    server = headers.get("server", "")
    if server:
        report.add_result(CheckResult(
            name="Server Header",
            category=CheckCategory.SECURITY,
            status=CheckStatus.PASS,
            message=f"Server: {server}",
            details={"server": server},
        ))
