"""Benchmark runner — measures Gate performance across scenarios.

Produces structured results: ops/sec, p50/p95/p99 latency, scaling curves.
Pure Python, no external benchmark framework needed.
"""

from __future__ import annotations

import statistics
import time
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class BenchResult:
    """Result of a single benchmark scenario."""
    name: str
    iterations: int
    total_seconds: float
    latencies_us: list[float] = field(repr=False)

    @property
    def ops_per_sec(self) -> float:
        return self.iterations / self.total_seconds if self.total_seconds > 0 else 0

    @property
    def p50_us(self) -> float:
        return _percentile(self.latencies_us, 50)

    @property
    def p95_us(self) -> float:
        return _percentile(self.latencies_us, 95)

    @property
    def p99_us(self) -> float:
        return _percentile(self.latencies_us, 99)

    @property
    def mean_us(self) -> float:
        return statistics.mean(self.latencies_us) if self.latencies_us else 0

    def summary_line(self) -> str:
        return (
            f"{self.name:<40} "
            f"{self.ops_per_sec:>10,.0f} ops/s  "
            f"p50={self.p50_us:>6.1f}us  "
            f"p95={self.p95_us:>6.1f}us  "
            f"p99={self.p99_us:>6.1f}us"
        )

    def markdown_row(self) -> str:
        """Format as a markdown table row."""
        return (
            f"| {self.name} "
            f"| {self.ops_per_sec:,.0f} "
            f"| {self.p50_us:.1f} "
            f"| {self.p95_us:.1f} "
            f"| {self.p99_us:.1f} |"
        )


def _percentile(data: list[float], pct: int) -> float:
    if not data:
        return 0.0
    s = sorted(data)
    idx = int(len(s) * pct / 100)
    return s[min(idx, len(s) - 1)]


def bench(name: str, fn: Callable[[], None], iterations: int = 10_000, warmup: int = 100) -> BenchResult:
    """Run a benchmark: warmup, then timed iterations."""
    for _ in range(warmup):
        fn()

    latencies = []
    start_total = time.perf_counter()
    for _ in range(iterations):
        t0 = time.perf_counter()
        fn()
        t1 = time.perf_counter()
        latencies.append((t1 - t0) * 1_000_000)  # microseconds
    end_total = time.perf_counter()

    return BenchResult(
        name=name,
        iterations=iterations,
        total_seconds=end_total - start_total,
        latencies_us=latencies,
    )


def markdown_report(results: list[BenchResult], title: str = "Gate Performance") -> str:
    """Generate a markdown report from benchmark results.

    Produces a table ready for docs, READMEs, or sales decks.
    """
    lines = [
        f"## {title}",
        "",
        "| Scenario | ops/s | p50 (µs) | p95 (µs) | p99 (µs) |",
        "|----------|------:|----------:|----------:|----------:|",
    ]
    for r in results:
        lines.append(r.markdown_row())
    lines.append("")
    if results:
        best = max(results, key=lambda r: r.ops_per_sec)
        lines.append(f"**Peak throughput:** {best.ops_per_sec:,.0f} ops/s ({best.name})")
    return "\n".join(lines)
