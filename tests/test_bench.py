"""Tests for benchmark runner and scenarios."""

from gate_bench.runner import bench, BenchResult
from gate_bench.scenarios import (
    bench_filter_normal,
    bench_filter_crisis,
    bench_envelope_build,
    bench_registration,
)


def test_bench_runner():
    counter = [0]
    def fn():
        counter[0] += 1
    result = bench("test", fn, iterations=100, warmup=10)
    assert result.iterations == 100
    assert counter[0] == 110  # warmup + iterations
    assert result.total_seconds > 0
    assert result.ops_per_sec > 0


def test_percentiles():
    result = BenchResult("test", 100, 1.0, latencies_us=list(range(100)))
    assert result.p50_us == 50.0
    assert result.p95_us == 95.0
    assert result.p99_us == 99.0


def test_filter_normal_runs():
    r = bench_filter_normal(n_tools=5, iterations=100)
    assert r.ops_per_sec > 0
    assert r.p99_us < 10_000  # should be well under 10ms


def test_filter_crisis_runs():
    r = bench_filter_crisis(n_tools=5, iterations=100)
    assert r.ops_per_sec > 0


def test_envelope_build_runs():
    r = bench_envelope_build(iterations=100)
    assert r.ops_per_sec > 0


def test_registration_runs():
    r = bench_registration(n_tools=10, iterations=100)
    assert r.ops_per_sec > 0


def test_summary_line_format():
    r = bench_filter_normal(n_tools=5, iterations=100)
    line = r.summary_line()
    assert "ops/s" in line
    assert "p50=" in line
    assert "p99=" in line
