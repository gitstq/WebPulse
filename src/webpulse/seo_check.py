"""SEO checks for web pages."""

from __future__ import annotations

import re

from .models import CheckCategory, CheckResult, CheckStatus, SiteReport


def check_seo(report: SiteReport) -> None:
    """Check SEO-related elements in the HTML response."""
    html = getattr(report, "_response_text", "")
    if not html:
        report.add_result(CheckResult(
            name="SEO Check",
            category=CheckCategory.SEO,
            status=CheckStatus.SKIP,
            message="No HTML content available for SEO analysis",
        ))
        return

    # Title tag
    title_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    if title_match:
        title = title_match.group(1).strip()
        title_len = len(title)
        if 10 <= title_len <= 60:
            report.add_result(CheckResult(
                name="Page Title",
                category=CheckCategory.SEO,
                status=CheckStatus.PASS,
                message=f"Title: \"{title[:60]}{'...' if len(title) > 60 else ''}\" ({title_len} chars)",
                details={"title": title, "length": title_len},
            ))
        elif title_len < 10:
            report.add_result(CheckResult(
                name="Page Title",
                category=CheckCategory.SEO,
                status=CheckStatus.WARN,
                message=f"Title too short: \"{title}\" ({title_len} chars, recommended 10-60)",
                details={"title": title, "length": title_len},
                severity=2,
            ))
        else:
            report.add_result(CheckResult(
                name="Page Title",
                category=CheckCategory.SEO,
                status=CheckStatus.WARN,
                message=f"Title too long: {title_len} chars (recommended 10-60, may be truncated in search results)",
                details={"title": title[:100], "length": title_len},
                severity=2,
            ))
    else:
        report.add_result(CheckResult(
            name="Page Title",
            category=CheckCategory.SEO,
            status=CheckStatus.FAIL,
            message="Missing <title> tag (critical for SEO)",
            severity=4,
        ))

    # Meta description
    desc_match = re.search(
        r'<meta\s+[^>]*name=["\']description["\'][^>]*content=["\']([^"\']*)["\']',
        html, re.IGNORECASE
    ) or re.search(
        r'<meta\s+[^>]*content=["\']([^"\']*)["\'][^>]*name=["\']description["\']',
        html, re.IGNORECASE
    )
    if desc_match:
        desc = desc_match.group(1).strip()
        desc_len = len(desc)
        if 50 <= desc_len <= 160:
            report.add_result(CheckResult(
                name="Meta Description",
                category=CheckCategory.SEO,
                status=CheckStatus.PASS,
                message=f"Meta description present ({desc_len} chars)",
                details={"description": desc[:100]},
            ))
        elif desc_len < 50:
            report.add_result(CheckResult(
                name="Meta Description",
                category=CheckCategory.SEO,
                status=CheckStatus.WARN,
                message=f"Meta description too short ({desc_len} chars, recommended 50-160)",
                details={"description": desc},
                severity=2,
            ))
        else:
            report.add_result(CheckResult(
                name="Meta Description",
                category=CheckCategory.SEO,
                status=CheckStatus.WARN,
                message=f"Meta description too long ({desc_len} chars, recommended 50-160)",
                details={"description": desc[:100]},
                severity=2,
            ))
    else:
        report.add_result(CheckResult(
            name="Meta Description",
            category=CheckCategory.SEO,
            status=CheckStatus.FAIL,
            message="Missing meta description (important for search result snippets)",
            severity=3,
        ))

    # Viewport meta tag
    viewport_match = re.search(
        r'<meta\s+[^>]*name=["\']viewport["\']',
        html, re.IGNORECASE
    )
    if viewport_match:
        report.add_result(CheckResult(
            name="Viewport Meta",
            category=CheckCategory.SEO,
            status=CheckStatus.PASS,
            message="Viewport meta tag present (mobile-friendly)",
        ))
    else:
        report.add_result(CheckResult(
            name="Viewport Meta",
            category=CheckCategory.SEO,
            status=CheckStatus.WARN,
            message="Missing viewport meta tag (not mobile-friendly)",
            severity=2,
        ))

    # Canonical URL
    canonical_match = re.search(
        r'<link\s+[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']*)["\']',
        html, re.IGNORECASE
    ) or re.search(
        r'<link\s+[^>]*href=["\']([^"\']*)["\'][^>]*rel=["\']canonical["\']',
        html, re.IGNORECASE
    )
    if canonical_match:
        report.add_result(CheckResult(
            name="Canonical URL",
            category=CheckCategory.SEO,
            status=CheckStatus.PASS,
            message=f"Canonical URL: {canonical_match.group(1)[:80]}",
            details={"url": canonical_match.group(1)},
        ))
    else:
        report.add_result(CheckResult(
            name="Canonical URL",
            category=CheckCategory.SEO,
            status=CheckStatus.WARN,
            message="Missing canonical URL (may cause duplicate content issues)",
            severity=1,
        ))

    # Heading structure (h1)
    h1_match = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.IGNORECASE | re.DOTALL)
    h1_count = len(re.findall(r"<h1[^>]*>", html, re.IGNORECASE))
    if h1_count == 1:
        h1_text = re.sub(r"<[^>]+>", "", h1_match.group(1)).strip() if h1_match else ""
        report.add_result(CheckResult(
            name="H1 Heading",
            category=CheckCategory.SEO,
            status=CheckStatus.PASS,
            message=f"Single H1 found: \"{h1_text[:60]}{'...' if len(h1_text) > 60 else ''}\"",
            details={"text": h1_text},
        ))
    elif h1_count == 0:
        report.add_result(CheckResult(
            name="H1 Heading",
            category=CheckCategory.SEO,
            status=CheckStatus.FAIL,
            message="Missing H1 heading (important for SEO and accessibility)",
            severity=3,
        ))
    else:
        report.add_result(CheckResult(
            name="H1 Heading",
            category=CheckCategory.SEO,
            status=CheckStatus.WARN,
            message=f"Multiple H1 headings found ({h1_count}) (should be exactly 1)",
            severity=2,
        ))

    # Open Graph tags
    og_tags = re.findall(r'<meta\s+[^>]*property=["\']og:(\w+)["\']', html, re.IGNORECASE)
    if og_tags:
        report.add_result(CheckResult(
            name="Open Graph Tags",
            category=CheckCategory.SEO,
            status=CheckStatus.PASS,
            message=f"{len(og_tags)} Open Graph tag(s) found: {', '.join(set(og_tags))}",
            details={"tags": list(set(og_tags))},
        ))
    else:
        report.add_result(CheckResult(
            name="Open Graph Tags",
            category=CheckCategory.SEO,
            status=CheckStatus.WARN,
            message="No Open Graph tags found (important for social media sharing)",
            severity=1,
        ))

    # Robots meta
    robots_match = re.search(
        r'<meta\s+[^>]*name=["\']robots["\'][^>]*content=["\']([^"\']*)["\']',
        html, re.IGNORECASE
    )
    if robots_match:
        content = robots_match.group(1).lower()
        if "noindex" in content:
            report.add_result(CheckResult(
                name="Robots Meta",
                category=CheckCategory.SEO,
                status=CheckStatus.WARN,
                message=f"Page has noindex directive: {content}",
                severity=3,
            ))
        else:
            report.add_result(CheckResult(
                name="Robots Meta",
                category=CheckCategory.SEO,
                status=CheckStatus.PASS,
                message=f"Robots meta: {content}",
            ))

    # Language attribute
    lang_match = re.search(r'<html[^>]*lang=["\']([^"\']+)["\']', html, re.IGNORECASE)
    if lang_match:
        report.add_result(CheckResult(
            name="HTML Language",
            category=CheckCategory.SEO,
            status=CheckStatus.PASS,
            message=f"Language declared: {lang_match.group(1)}",
        ))
    else:
        report.add_result(CheckResult(
            name="HTML Language",
            category=CheckCategory.SEO,
            status=CheckStatus.WARN,
            message="Missing lang attribute on <html> tag",
            severity=1,
        ))
