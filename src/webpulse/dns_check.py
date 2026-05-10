"""DNS record checks."""

from __future__ import annotations

import dns.resolver
from dns.exception import DNSException

from .models import CheckCategory, CheckResult, CheckStatus, SiteReport


def check_dns(report: SiteReport) -> None:
    """Check DNS records and configuration."""
    hostname = report.hostname
    if not hostname:
        report.add_result(CheckResult(
            name="DNS Check",
            category=CheckCategory.DNS,
            status=CheckStatus.SKIP,
            message="No hostname to check",
        ))
        return

    # A/AAAA records
    try:
        a_records = dns.resolver.resolve(hostname, "A")
        a_ips = [str(r) for r in a_records]
        report.add_result(CheckResult(
            name="A Records",
            category=CheckCategory.DNS,
            status=CheckStatus.PASS,
            message=f"{len(a_ips)} A record(s) found",
            details={"records": a_ips},
        ))
    except DNSException as e:
        report.add_result(CheckResult(
            name="A Records",
            category=CheckCategory.DNS,
            status=CheckStatus.WARN,
            message=f"No A records found: {e}",
            severity=2,
        ))

    # AAAA records (IPv6)
    try:
        aaaa_records = dns.resolver.resolve(hostname, "AAAA")
        aaaa_ips = [str(r) for r in aaaa_records]
        report.add_result(CheckResult(
            name="AAAA Records (IPv6)",
            category=CheckCategory.DNS,
            status=CheckStatus.PASS,
            message=f"{len(aaaa_ips)} AAAA record(s) found (IPv6 enabled)",
            details={"records": aaaa_ips},
        ))
    except (DNSException, dns.resolver.NoAnswer):
        report.add_result(CheckResult(
            name="AAAA Records (IPv6)",
            category=CheckCategory.DNS,
            status=CheckStatus.WARN,
            message="No AAAA records found (IPv6 not enabled)",
            severity=1,
        ))

    # MX records (email)
    try:
        mx_records = dns.resolver.resolve(hostname, "MX")
        mx_servers = [f"{r.exchange} (priority {r.preference})" for r in mx_records]
        report.add_result(CheckResult(
            name="MX Records",
            category=CheckCategory.DNS,
            status=CheckStatus.PASS,
            message=f"{len(mx_servers)} MX record(s) found",
            details={"records": mx_servers},
        ))
    except (DNSException, dns.resolver.NoAnswer):
        report.add_result(CheckResult(
            name="MX Records",
            category=CheckCategory.DNS,
            status=CheckStatus.WARN,
            message="No MX records found (no email configured for this domain)",
            severity=0,
        ))

    # NS records
    try:
        ns_records = dns.resolver.resolve(hostname, "NS")
        ns_servers = [str(r) for r in ns_records]
        report.add_result(CheckResult(
            name="NS Records",
            category=CheckCategory.DNS,
            status=CheckStatus.PASS,
            message=f"{len(ns_servers)} nameserver(s)",
            details={"records": ns_servers},
        ))
    except DNSException as e:
        report.add_result(CheckResult(
            name="NS Records",
            category=CheckCategory.DNS,
            status=CheckStatus.FAIL,
            message=f"NS lookup failed: {e}",
            severity=3,
        ))

    # TXT records (SPF)
    try:
        txt_records = dns.resolver.resolve(hostname, "TXT")
        txt_values = [str(r).strip('"') for r in txt_records]
        spf_found = any(v.startswith("v=spf1") for v in txt_values)
        dmarc_found = False

        # Check DMARC
        try:
            dmarc_records = dns.resolver.resolve(f"_dmarc.{hostname}", "TXT")
            dmarc_values = [str(r).strip('"') for r in dmarc_records]
            dmarc_found = any("v=DMARC1" in v for v in dmarc_values)
        except DNSException:
            pass

        if spf_found:
            report.add_result(CheckResult(
                name="SPF Record",
                category=CheckCategory.DNS,
                status=CheckStatus.PASS,
                message="SPF record found (email spoofing protection)",
            ))
        else:
            report.add_result(CheckResult(
                name="SPF Record",
                category=CheckCategory.DNS,
                status=CheckStatus.WARN,
                message="No SPF record found (vulnerable to email spoofing)",
                severity=2,
            ))

        if dmarc_found:
            report.add_result(CheckResult(
                name="DMARC Record",
                category=CheckCategory.DNS,
                status=CheckStatus.PASS,
                message="DMARC record found (email authentication)",
            ))
        else:
            report.add_result(CheckResult(
                name="DMARC Record",
                category=CheckCategory.DNS,
                status=CheckStatus.WARN,
                message="No DMARC record found (recommended for email security)",
                severity=1,
            ))

        report.add_result(CheckResult(
            name="TXT Records",
            category=CheckCategory.DNS,
            status=CheckStatus.PASS,
            message=f"{len(txt_values)} TXT record(s) found",
            details={"records": txt_values[:5]},  # Limit output
        ))

    except (DNSException, dns.resolver.NoAnswer):
        report.add_result(CheckResult(
            name="TXT/SPF Records",
            category=CheckCategory.DNS,
            status=CheckStatus.WARN,
            message="No TXT records found",
            severity=1,
        ))

    # CAA records (Certificate Authority Authorization)
    try:
        caa_records = dns.resolver.resolve(hostname, "CAA")
        caa_values = [f"{r.flags} {r.tag} {r.value}" for r in caa_records]
        report.add_result(CheckResult(
            name="CAA Records",
            category=CheckCategory.DNS,
            status=CheckStatus.PASS,
            message=f"{len(caa_values)} CAA record(s) (CA authorized)",
            details={"records": caa_values},
        ))
    except (DNSException, dns.resolver.NoAnswer):
        report.add_result(CheckResult(
            name="CAA Records",
            category=CheckCategory.DNS,
            status=CheckStatus.WARN,
            message="No CAA records found (any CA can issue certificates)",
            severity=1,
        ))
