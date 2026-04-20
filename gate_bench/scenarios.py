"""Benchmark scenarios — predefined tests for Gate performance.

Covers: filter latency, tool count scaling, mode zones, envelope signing.
"""

from __future__ import annotations

from maelstrom_gate.core import Gate, Tool
from maelstrom_gate.envelope import build_envelope

from gate_bench.runner import bench, BenchResult


def _make_tools(n: int) -> list[Tool]:
    classes = ["read_only", "advisory", "external_action", "state_mutation", "high_impact"]
    return [
        Tool(name=f"tool_{i}", execution_class=classes[i % len(classes)])
        for i in range(n)
    ]


def bench_filter_normal(n_tools: int = 10, iterations: int = 10_000) -> BenchResult:
    """Filter at normal mode (0.0) — all tools visible."""
    gate = Gate()
    gate.add_tools(_make_tools(n_tools))
    return bench(f"filter_normal ({n_tools} tools)", lambda: gate.filter(0.0), iterations)


def bench_filter_crisis(n_tools: int = 10, iterations: int = 10_000) -> BenchResult:
    """Filter at crisis mode (0.9) — heavy suppression."""
    gate = Gate()
    gate.add_tools(_make_tools(n_tools))
    return bench(f"filter_crisis ({n_tools} tools)", lambda: gate.filter(0.9), iterations)


def bench_filter_scaling(tool_counts: list[int] | None = None, iterations: int = 5_000) -> list[BenchResult]:
    """Filter latency across increasing tool counts."""
    counts = tool_counts or [5, 10, 25, 50, 100, 250, 500]
    results = []
    for n in counts:
        gate = Gate()
        gate.add_tools(_make_tools(n))
        r = bench(f"filter_scale ({n} tools)", lambda: gate.filter(0.5), iterations)
        results.append(r)
    return results


def bench_envelope_build(iterations: int = 5_000) -> BenchResult:
    """Build a signed authorization envelope."""
    tool = Tool(name="test_tool", execution_class="read_only")
    key = "bench-signing-key"
    return bench(
        "envelope_build",
        lambda: build_envelope(tool, 0.3, "bench_ctx", key),
        iterations,
    )


def bench_registration(n_tools: int = 100, iterations: int = 5_000) -> BenchResult:
    """Register n tools from scratch."""
    tools = _make_tools(n_tools)
    def fn():
        gate = Gate()
        gate.add_tools(tools)
    return bench(f"register ({n_tools} tools)", fn, iterations)


def run_all() -> list[BenchResult]:
    """Run the standard benchmark suite."""
    results = [
        bench_filter_normal(10),
        bench_filter_normal(100),
        bench_filter_crisis(10),
        bench_filter_crisis(100),
        bench_envelope_build(),
        bench_registration(100),
    ]
    results.extend(bench_filter_scaling())
    return results
