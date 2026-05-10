"""Accessibility checks for web pages."""

from __future__ import annotations

import re

from .models import CheckCategory, CheckResult, CheckStatus, SiteReport


def check_accessibility(report: SiteReport) -> None:
    """Check basic accessibility features."""
    html = getattr(report, "_response_text", "")
    if not html:
        report.add_result(CheckResult(
            name="Accessibility Check",
            category=CheckCategory.ACCESSIBILITY,
            status=CheckStatus.SKIP,
            message="No HTML content available for accessibility analysis",
        ))
        return

    # Language attribute (already checked in SEO, but critical for a11y)
    lang_match = re.search(r'<html[^>]*lang=["\']([^"\']+)["\']', html, re.IGNORECASE)
    if not lang_match:
        report.add_result(CheckResult(
            name="Language Attribute",
            category=CheckCategory.ACCESSIBILITY,
            status=CheckStatus.FAIL,
            message="Missing lang attribute (screen readers need this)",
            severity=3,
        ))

    # Alt text on images
    img_tags = re.findall(r"<img[^>]*>", html, re.IGNORECASE)
    if img_tags:
        missing_alt = 0
        has_alt = 0
        empty_alt = 0
        for img in img_tags:
            alt_match = re.search(r'alt=["\']([^"\']*)["\']', img, re.IGNORECASE)
            if not alt_match:
                missing_alt += 1
            elif alt_match.group(1).strip() == "":
                empty_alt += 1
            else:
                has_alt += 1

        total = len(img_tags)
        if missing_alt == 0 and empty_alt == 0:
            report.add_result(CheckResult(
                name="Image Alt Text",
                category=CheckCategory.ACCESSIBILITY,
                status=CheckStatus.PASS,
                message=f"All {total} image(s) have alt text",
                details={"total": total, "with_alt": has_alt},
            ))
        elif missing_alt == 0:
            report.add_result(CheckResult(
                name="Image Alt Text",
                category=CheckCategory.ACCESSIBILITY,
                status=CheckStatus.PASS,
                message=f"{has_alt}/{total} images have alt text, {empty_alt} decorative (empty alt)",
                details={"total": total, "with_alt": has_alt, "empty_alt": empty_alt},
            ))
        else:
            report.add_result(CheckResult(
                name="Image Alt Text",
                category=CheckCategory.ACCESSIBILITY,
                status=CheckStatus.FAIL,
                message=f"{missing_alt}/{total} image(s) missing alt text",
                details={"total": total, "with_alt": has_alt, "missing_alt": missing_alt, "empty_alt": empty_alt},
                severity=3,
            ))
    else:
        report.add_result(CheckResult(
            name="Image Alt Text",
            category=CheckCategory.ACCESSIBILITY,
            status=CheckStatus.PASS,
            message="No images found on page",
        ))

    # Form labels
    form_inputs = re.findall(r"<input[^>]*>", html, re.IGNORECASE)
    if form_inputs:
        # Check for associated labels
        label_for_attrs = re.findall(r'<label[^>]*for=["\']([^"\']+)["\']', html, re.IGNORECASE)
        aria_labels = re.findall(r'aria-label=["\']([^"\']+)["\']', html, re.IGNORECASE)
        labeled_inputs = len(label_for_attrs) + len(aria_labels)
        unlabeled = len(form_inputs) - labeled_inputs

        if unlabeled <= 0:
            report.add_result(CheckResult(
                name="Form Labels",
                category=CheckCategory.ACCESSIBILITY,
                status=CheckStatus.PASS,
                message=f"All {len(form_inputs)} form input(s) appear to have labels",
                details={"inputs": len(form_inputs), "labels": labeled_inputs},
            ))
        else:
            report.add_result(CheckResult(
                name="Form Labels",
                category=CheckCategory.ACCESSIBILITY,
                status=CheckStatus.WARN,
                message=f"~{unlabeled} form input(s) may be missing labels",
                details={"inputs": len(form_inputs), "labels": labeled_inputs},
                severity=2,
            ))

    # Document structure
    has_main = bool(re.search(r"<main[^>]*>", html, re.IGNORECASE))
    has_nav = bool(re.search(r"<nav[^>]*>", html, re.IGNORECASE))
    has_header = bool(re.search(r"<header[^>]*>", html, re.IGNORECASE))
    has_footer = bool(re.search(r"<footer[^>]*>", html, re.IGNORECASE))

    landmarks = []
    if has_main:
        landmarks.append("main")
    if has_nav:
        landmarks.append("nav")
    if has_header:
        landmarks.append("header")
    if has_footer:
        landmarks.append("footer")

    if has_main:
        report.add_result(CheckResult(
            name="Landmark Regions",
            category=CheckCategory.ACCESSIBILITY,
            status=CheckStatus.PASS,
            message=f"Semantic landmarks found: {', '.join(landmarks)}",
            details={"landmarks": landmarks},
        ))
    else:
        report.add_result(CheckResult(
            name="Landmark Regions",
            category=CheckCategory.ACCESSIBILITY,
            status=CheckStatus.WARN,
            message="Missing <main> landmark (important for screen reader navigation)",
            severity=2,
            details={"landmarks": landmarks},
        ))

    # ARIA attributes
    aria_attrs = re.findall(r'aria-\w+=["\'][^"\']*["\']', html, re.IGNORECASE)
    if aria_attrs:
        report.add_result(CheckResult(
            name="ARIA Attributes",
            category=CheckCategory.ACCESSIBILITY,
            status=CheckStatus.PASS,
            message=f"{len(aria_attrs)} ARIA attribute(s) found",
            details={"count": len(aria_attrs)},
        ))
