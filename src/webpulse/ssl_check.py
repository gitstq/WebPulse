"""SSL/TLS certificate checks."""

from __future__ import annotations

import ssl
import socket
from datetime import datetime, timezone
from urllib.parse import urlparse

from .models import CheckCategory, CheckResult, CheckStatus, SiteReport


def check_ssl(report: SiteReport) -> None:
    """Check SSL/TLS certificate validity and configuration."""
    hostname = report.hostname
    port = 443

    try:
        context = ssl.create_default_context()
        with socket.create_connection((hostname, port), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                version = ssock.version()
                cipher = ssock.cipher()
                shared_ciphers = ssock.shared_ciphers() or []

        # TLS version check
        tls_version = version or "unknown"
        weak_versions = {"TLSv1", "TLSv1.1", "SSLv2", "SSLv3"}
        if tls_version in weak_versions:
            report.add_result(CheckResult(
                name="TLS Version",
                category=CheckCategory.SSL,
                status=CheckStatus.FAIL,
                message=f"Weak TLS version: {tls_version}",
                details={"version": tls_version},
                severity=4,
            ))
        elif tls_version == "TLSv1.2":
            report.add_result(CheckResult(
                name="TLS Version",
                category=CheckCategory.SSL,
                status=CheckStatus.WARN,
                message=f"TLS {tls_version} (acceptable, but TLS 1.3 recommended)",
                details={"version": tls_version},
                severity=1,
            ))
        else:
            report.add_result(CheckResult(
                name="TLS Version",
                category=CheckCategory.SSL,
                status=CheckStatus.PASS,
                message=f"TLS {tls_version}",
                details={"version": tls_version},
            ))

        # Cipher check
        if cipher:
            cipher_name, cipher_protocol, cipher_bits = cipher
            if cipher_bits < 128:
                report.add_result(CheckResult(
                    name="Cipher Strength",
                    category=CheckCategory.SSL,
                    status=CheckStatus.FAIL,
                    message=f"Weak cipher: {cipher_name} ({cipher_bits} bits)",
                    details={"cipher": cipher_name, "bits": cipher_bits},
                    severity=4,
                ))
            elif cipher_bits < 256:
                report.add_result(CheckResult(
                    name="Cipher Strength",
                    category=CheckCategory.SSL,
                    status=CheckStatus.WARN,
                    message=f"Adequate cipher: {cipher_name} ({cipher_bits} bits)",
                    details={"cipher": cipher_name, "bits": cipher_bits},
                    severity=1,
                ))
            else:
                report.add_result(CheckResult(
                    name="Cipher Strength",
                    category=CheckCategory.SSL,
                    status=CheckStatus.PASS,
                    message=f"Strong cipher: {cipher_name} ({cipher_bits} bits)",
                    details={"cipher": cipher_name, "bits": cipher_bits},
                ))

        # Certificate expiry check
        if cert:
            not_before = cert.get("notBefore", "")
            not_after = cert.get("notAfter", "")

            if not_after:
                try:
                    expiry_date = datetime.strptime(
                        not_after, "%b %d %H:%M:%S %Y %Z"
                    ).replace(tzinfo=timezone.utc)
                    now = datetime.now(timezone.utc)
                    days_remaining = (expiry_date - now).days

                    if days_remaining < 0:
                        report.add_result(CheckResult(
                            name="Certificate Expiry",
                            category=CheckCategory.SSL,
                            status=CheckStatus.FAIL,
                            message=f"Certificate EXPIRED {abs(days_remaining)} days ago",
                            details={"expiry_date": not_after, "days_remaining": days_remaining},
                            severity=4,
                        ))
                    elif days_remaining <= 7:
                        report.add_result(CheckResult(
                            name="Certificate Expiry",
                            category=CheckCategory.SSL,
                            status=CheckStatus.FAIL,
                            message=f"Certificate expires in {days_remaining} days (CRITICAL)",
                            details={"expiry_date": not_after, "days_remaining": days_remaining},
                            severity=4,
                        ))
                    elif days_remaining <= 30:
                        report.add_result(CheckResult(
                            name="Certificate Expiry",
                            category=CheckCategory.SSL,
                            status=CheckStatus.WARN,
                            message=f"Certificate expires in {days_remaining} days",
                            details={"expiry_date": not_after, "days_remaining": days_remaining},
                            severity=3,
                        ))
                    elif days_remaining <= 90:
                        report.add_result(CheckResult(
                            name="Certificate Expiry",
                            category=CheckCategory.SSL,
                            status=CheckStatus.WARN,
                            message=f"Certificate expires in {days_remaining} days",
                            details={"expiry_date": not_after, "days_remaining": days_remaining},
                            severity=1,
                        ))
                    else:
                        report.add_result(CheckResult(
                            name="Certificate Expiry",
                            category=CheckCategory.SSL,
                            status=CheckStatus.PASS,
                            message=f"Certificate valid for {days_remaining} more days",
                            details={"expiry_date": not_after, "days_remaining": days_remaining},
                        ))
                except ValueError:
                    report.add_result(CheckResult(
                        name="Certificate Expiry",
                        category=CheckCategory.SSL,
                        status=CheckStatus.ERROR,
                        message=f"Could not parse certificate date: {not_after}",
                        severity=2,
                    ))

            # Subject Alternative Names
            san = cert.get("subjectAltName", ())
            if hostname not in [name for typ, name in san if typ == "DNS"]:
                report.add_result(CheckResult(
                    name="Hostname Match",
                    category=CheckCategory.SSL,
                    status=CheckStatus.WARN,
                    message=f"Hostname '{hostname}' not found in SAN list",
                    details={"san_count": len(san)},
                    severity=2,
                ))
            else:
                report.add_result(CheckResult(
                    name="Hostname Match",
                    category=CheckCategory.SSL,
                    status=CheckStatus.PASS,
                    message=f"Hostname '{hostname}' matches certificate",
                ))

            # Issuer check
            issuer = dict(x[0] for x in cert.get("issuer", ()))
            org = issuer.get("organizationName", "Unknown")
            report.add_result(CheckResult(
                name="Certificate Issuer",
                category=CheckCategory.SSL,
                status=CheckStatus.PASS,
                message=f"Issued by: {org}",
                details={"issuer": org},
            ))

    except ssl.SSLCertVerificationError as e:
        report.add_result(CheckResult(
            name="SSL Certificate",
            category=CheckCategory.SSL,
            status=CheckStatus.FAIL,
            message=f"Certificate verification failed: {e.verify_message}",
            details={"error": str(e)},
            severity=4,
        ))
    except socket.timeout:
        report.add_result(CheckResult(
            name="SSL Connection",
            category=CheckCategory.SSL,
            status=CheckStatus.ERROR,
            message="SSL connection timed out",
            severity=3,
        ))
    except ConnectionRefusedError:
        report.add_result(CheckResult(
            name="SSL Connection",
            category=CheckCategory.SSL,
            status=CheckStatus.SKIP,
            message="Connection refused on port 443 (site may not use HTTPS)",
        ))
    except Exception as e:
        report.add_result(CheckResult(
            name="SSL Certificate",
            category=CheckCategory.SSL,
            status=CheckStatus.ERROR,
            message=f"SSL check error: {e}",
            severity=2,
        ))
