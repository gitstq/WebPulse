"""Core data models for WebPulse check results."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class CheckStatus(str, Enum):
    """Status of a single check item."""
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"
    ERROR = "error"
    SKIP = "skip"


class CheckCategory(str, Enum):
    """Category of a check item."""
    SSL = "ssl"
    SECURITY = "security"
    PERFORMANCE = "performance"
    SEO = "seo"
    DNS = "dns"
    ACCESSIBILITY = "accessibility"
    CONNECTIVITY = "connectivity"


@dataclass
class CheckResult:
    """Result of a single check item."""
    name: str
    category: CheckCategory
    status: CheckStatus
    message: str
    details: dict[str, Any] = field(default_factory=dict)
    severity: int = 0  # 0=info, 1=low, 2=medium, 3=high, 4=critical

    @property
    def icon(self) -> str:
        status_icons = {
            CheckStatus.PASS: "✅",
            CheckStatus.WARN: "⚠️",
            CheckStatus.FAIL: "❌",
            CheckStatus.ERROR: "💥",
            CheckStatus.SKIP: "⏭️",
        }
        return status_icons.get(self.status, "❓")

    @property
    def color(self) -> str:
        status_colors = {
            CheckStatus.PASS: "green",
            CheckStatus.WARN: "yellow",
            CheckStatus.FAIL: "red",
            CheckStatus.ERROR: "bold red",
            CheckStatus.SKIP: "dim",
        }
        return status_colors.get(self.status, "white")


@dataclass
class SiteReport:
    """Complete health report for a website."""
    url: str
    hostname: str
    ip_address: str = ""
    response_time_ms: float = 0.0
    http_status_code: int = 0
    results: list[CheckResult] = field(default_factory=list)
    total_checks: int = 0
    passed: int = 0
    warnings: int = 0
    failed: int = 0
    errors: int = 0
    skipped: int = 0
    score: float = 0.0  # 0-100 health score

    def compute_summary(self) -> None:
        """Compute summary statistics from results."""
        self.total_checks = len(self.results)
        self.passed = sum(1 for r in self.results if r.status == CheckStatus.PASS)
        self.warnings = sum(1 for r in self.results if r.status == CheckStatus.WARN)
        self.failed = sum(1 for r in self.results if r.status == CheckStatus.FAIL)
        self.errors = sum(1 for r in self.results if r.status == CheckStatus.ERROR)
        self.skipped = sum(1 for r in self.results if r.status == CheckStatus.SKIP)
        # Health score: pass=100, warn=50, fail=0, error=0, skip=excluded
        if self.total_checks > 0:
            active = self.total_checks - self.skipped
            if active > 0:
                total_score = (
                    self.passed * 100
                    + self.warnings * 50
                    + self.failed * 0
                    + self.errors * 0
                )
                self.score = round(total_score / active, 1)

    def add_result(self, result: CheckResult) -> None:
        """Add a check result and recompute summary."""
        self.results.append(result)
        self.compute_summary()
