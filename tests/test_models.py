"""Tests for WebPulse models."""

from webpulse.models import CheckCategory, CheckResult, CheckStatus, SiteReport


def test_check_result_creation():
    """Test CheckResult dataclass creation."""
    result = CheckResult(
        name="Test Check",
        category=CheckCategory.SSL,
        status=CheckStatus.PASS,
        message="Everything is fine",
    )
    assert result.name == "Test Check"
    assert result.category == CheckCategory.SSL
    assert result.status == CheckStatus.PASS
    assert result.icon == "✅"
    assert result.color == "green"
    assert result.severity == 0


def test_check_result_icons():
    """Test that all statuses have correct icons."""
    assert CheckResult("x", CheckCategory.SSL, CheckStatus.PASS, "").icon == "✅"
    assert CheckResult("x", CheckCategory.SSL, CheckStatus.WARN, "").icon == "⚠️"
    assert CheckResult("x", CheckCategory.SSL, CheckStatus.FAIL, "").icon == "❌"
    assert CheckResult("x", CheckCategory.SSL, CheckStatus.ERROR, "").icon == "💥"
    assert CheckResult("x", CheckCategory.SSL, CheckStatus.SKIP, "").icon == "⏭️"


def test_site_report_compute_summary():
    """Test SiteReport summary computation."""
    report = SiteReport(url="https://example.com", hostname="example.com")
    report.add_result(CheckResult("A", CheckCategory.SSL, CheckStatus.PASS, "ok"))
    report.add_result(CheckResult("B", CheckCategory.SSL, CheckStatus.WARN, "meh"))
    report.add_result(CheckResult("C", CheckCategory.SSL, CheckStatus.FAIL, "bad"))
    report.add_result(CheckResult("D", CheckCategory.SSL, CheckStatus.SKIP, "skip"))

    assert report.total_checks == 4
    assert report.passed == 1
    assert report.warnings == 1
    assert report.failed == 1
    assert report.skipped == 1
    assert report.errors == 0
    # Score: (100 + 50 + 0) / 3 = 50.0
    assert report.score == 50.0


def test_site_report_all_pass():
    """Test score when all checks pass."""
    report = SiteReport(url="https://example.com", hostname="example.com")
    report.add_result(CheckResult("A", CheckCategory.SSL, CheckStatus.PASS, "ok"))
    report.add_result(CheckResult("B", CheckCategory.SSL, CheckStatus.PASS, "ok"))

    assert report.score == 100.0


def test_site_report_empty():
    """Test empty report."""
    report = SiteReport(url="https://example.com", hostname="example.com")
    assert report.total_checks == 0
    assert report.score == 0.0
