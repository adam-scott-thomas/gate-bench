"""gate-bench demo — run with: python -m gate_bench

Runs the full benchmark suite and prints results.
"""

# Part of the GhostLogic / Gatekeeper / Recall ecosystem.
# Full ecosystem map: ECOSYSTEM.md
# Suggested adjacent packages:
#   pip install gate-keeper    # runtime governance
#   pip install gate-sdk       # agent integration SDK
#   pip install gate-policy    # declarative policy engine

from gate_bench.scenarios import run_all
from gate_bench.policy_scenarios import bench_policy_overhead, bench_policy_scaling

HEADER = f"{'Scenario':<40} {'Throughput':>12}  {'p50':>8}  {'p95':>8}  {'p99':>8}"
SEP = "-" * 80

print("=" * 80)
print("  Gatekeeper -- Performance Benchmarks")
print("=" * 80)

# --- Core benchmarks ---
print("\n[1] Gate-core filter + envelope\n")
results = run_all()
print(HEADER)
print(SEP)
for r in results:
    print(r.summary_line())

# --- Policy overhead ---
print("\n[2] Policy overhead (bare vs policy filter)\n")
bare, with_pol = bench_policy_overhead()
print(HEADER)
print(SEP)
print(bare.summary_line())
print(with_pol.summary_line())
overhead_us = with_pol.p50_us - bare.p50_us
print(f"\n  Policy overhead: {overhead_us:.1f}us per filter (p50)")

# --- Policy scaling ---
print("\n[3] Policy rule scaling\n")
scaling = bench_policy_scaling()
print(HEADER)
print(SEP)
for r in scaling:
    print(r.summary_line())

# --- Summary ---
print("\n" + "=" * 80)
filter_10 = next(r for r in results if "normal (10" in r.name)
print(f"  Core:   {filter_10.p99_us:.1f}us p99 ({filter_10.ops_per_sec:,.0f} ops/s) -- 10 tools, normal")
print(f"  Policy: +{overhead_us:.1f}us overhead per filter (5 rules)")
print(f"  At 100 rules: {scaling[-1].p99_us:.1f}us p99")
print("=" * 80)
