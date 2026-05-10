"""WebPulse CLI - Main entry point."""

from __future__ import annotations

import asyncio
import sys
from typing import Optional

import typer
from rich.console import Console

from . import __version__
from .connectivity import check_connectivity
from .ssl_check import check_ssl
from .security import check_security_headers
from .dns_check import check_dns
from .seo_check import check_seo
from .performance import check_performance
from .accessibility import check_accessibility
from .report import render_report, export_json, export_markdown

app = typer.Typer(
    name="webpulse",
    help="🌐 WebPulse - Lightweight Website Health Intelligence Detection Engine CLI",
    no_args_is_help=True,
    add_completion=False,
)
console = Console()


def version_callback(value: bool) -> None:
    """Show version and exit."""
    if value:
        console.print(f"WebPulse v{__version__}")
        raise typer.Exit()


@app.callback(invoke_without_command=True)
def main(
    version: bool = typer.Option(
        False,
        "--version", "-V",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit",
    ),
) -> None:
    """🌐 WebPulse - Lightweight Website Health Intelligence Detection Engine CLI."""
    pass


@app.command()
def scan(
    url: str = typer.Argument(
        ...,
        help="Target URL to scan (e.g., https://example.com)",
    ),
    category: Optional[str] = typer.Option(
        None,
        "--category", "-c",
        help="Specific category to check: ssl, security, performance, seo, dns, accessibility, connectivity",
    ),
    timeout: float = typer.Option(
        10.0,
        "--timeout", "-t",
        help="HTTP request timeout in seconds",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose", "-v",
        help="Show detailed check information",
    ),
    json_output: Optional[str] = typer.Option(
        None,
        "--json", "-j",
        help="Export report as JSON file",
    ),
    markdown_output: Optional[str] = typer.Option(
        None,
        "--markdown", "-m",
        help="Export report as Markdown file",
    ),
    no_ssl: bool = typer.Option(
        False,
        "--no-ssl",
        help="Skip SSL/TLS checks",
    ),
    no_dns: bool = typer.Option(
        False,
        "--no-dns",
        help="Skip DNS checks",
    ),
    no_security: bool = typer.Option(
        False,
        "--no-security",
        help="Skip security header checks",
    ),
    no_seo: bool = typer.Option(
        False,
        "--no-seo",
        help="Skip SEO checks",
    ),
    no_performance: bool = typer.Option(
        False,
        "--no-performance",
        help="Skip performance checks",
    ),
    no_accessibility: bool = typer.Option(
        False,
        "--no-accessibility",
        help="Skip accessibility checks",
    ),
) -> None:
    """Scan a website and generate a comprehensive health report."""
    # Normalize URL
    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"

    console.print(f"\n🔍 [bold cyan]Scanning[/bold cyan] {url} ...\n")

    async def _run() -> None:
        # Step 1: Connectivity check (always runs)
        report = await check_connectivity(url, timeout=timeout)

        # If connectivity failed completely, skip other checks
        if not hasattr(report, "_response_headers"):
            render_report(report, verbose=verbose)
            if json_output:
                export_json(report, json_output)
            if markdown_output:
                export_markdown(report, markdown_output)
            return

        # Step 2: Category-specific checks
        valid_categories = {
            "ssl", "security", "performance", "seo", "dns", "accessibility", "connectivity"
        }

        if category:
            cat_lower = category.lower()
            if cat_lower not in valid_categories:
                console.print(f"❌ Unknown category: {category}")
                console.print(f"   Valid categories: {', '.join(sorted(valid_categories))}")
                raise typer.Exit(1)

        should_run = {
            "ssl": not no_ssl and (category is None or category.lower() == "ssl"),
            "security": not no_security and (category is None or category.lower() == "security"),
            "performance": not no_performance and (category is None or category.lower() == "performance"),
            "seo": not no_seo and (category is None or category.lower() == "seo"),
            "dns": not no_dns and (category is None or category.lower() == "dns"),
            "accessibility": not no_accessibility and (category is None or category.lower() == "accessibility"),
        }

        if should_run["ssl"]:
            console.print("  🔒 Checking SSL/TLS...")
            check_ssl(report)

        if should_run["security"]:
            console.print("  🛡️  Checking security headers...")
            check_security_headers(report)

        if should_run["dns"]:
            console.print("  🌐 Checking DNS records...")
            check_dns(report)

        if should_run["performance"]:
            console.print("  ⚡ Checking performance...")
            check_performance(report)

        if should_run["seo"]:
            console.print("  🔍 Checking SEO...")
            check_seo(report)

        if should_run["accessibility"]:
            console.print("  ♿ Checking accessibility...")
            check_accessibility(report)

        console.print()

        # Step 3: Render report
        render_report(report, verbose=verbose)

        # Step 4: Export if requested
        if json_output:
            export_json(report, json_output)
        if markdown_output:
            export_markdown(report, markdown_output)

        # Exit code based on results
        if report.failed > 0 or report.errors > 0:
            raise typer.Exit(1)

    try:
        asyncio.run(_run())
    except KeyboardInterrupt:
        console.print("\n\n⚠️ Scan cancelled by user.")
        raise typer.Exit(130)


@app.command()
def categories() -> None:
    """List all available check categories."""
    table_data = [
        ("🔗 Connectivity", "DNS resolution, HTTP status, response time"),
        ("🔒 SSL/TLS", "Certificate validity, TLS version, cipher strength"),
        ("🛡️ Security", "Security headers (HSTS, CSP, X-Frame-Options, etc.)"),
        ("🌐 DNS", "A/AAAA/MX/NS/TXT records, SPF, DMARC, CAA"),
        ("⚡ Performance", "Compression, caching, page size, inline resources"),
        ("🔍 SEO", "Title, meta description, headings, Open Graph, canonical"),
        ("♿ Accessibility", "Alt text, form labels, landmarks, ARIA attributes"),
    ]
    console.print("\n📋 [bold]Available Check Categories:[/bold]\n")
    for name, desc in table_data:
        console.print(f"  {name}")
        console.print(f"    [dim]{desc}[/dim]\n")


if __name__ == "__main__":
    app()
