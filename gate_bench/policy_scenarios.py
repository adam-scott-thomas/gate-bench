"""Policy-aware benchmarks — measures overhead of gate-policy on top of gate-core."""

from __future__ import annotations

from maelstrom_gate.core import Gate, Tool
from gate_policy.integration import PolicyGate
from gate_policy.models import Policy, Rule, Condition, Effect

from gate_bench.runner import bench, BenchResult


def _make_tools(n: int) -> list[Tool]:
    classes = ["read_only", "advisory", "external_action", "state_mutation", "high_impact"]
    return [Tool(name=f"tool_{i}", execution_class=classes[i % len(classes)]) for i in range(n)]


def _make_policy(n_rules: int) -> Policy:
    rules = []
    for i in range(n_rules):
        rules.append(Rule(
            name=f"rule_{i}",
            effect=Effect.DENY,
            execution_classes=frozenset({"high_impact"}),
            conditions=(Condition(field=f"field_{i}", operator="eq", value=True),),
            priority=i,
        ))
    return Policy(name="bench-policy", rules=tuple(rules), default_effect=Effect.ALLOW)


def bench_policy_filter(n_tools: int = 10, n_rules: int = 5, iterations: int = 5_000) -> BenchResult:
    """PolicyGate.filter() — mode + policy evaluation."""
    gate = Gate()
    gate.add_tools(_make_tools(n_tools))
    pg = PolicyGate(gate, _make_policy(n_rules))
    ctx = {"role": "developer", "human_approved": False}
    return bench(f"policy_filter ({n_tools}t, {n_rules}r)", lambda: pg.filter(0.3, ctx), iterations)


def bench_policy_scaling(rule_counts: list[int] | None = None, iterations: int = 3_000) -> list[BenchResult]:
    """Policy evaluation cost as rules increase."""
    counts = rule_counts or [1, 5, 10, 25, 50, 100]
    results = []
    for n in counts:
        gate = Gate()
        gate.add_tools(_make_tools(20))
        pg = PolicyGate(gate, _make_policy(n))
        ctx = {"role": "dev"}
        r = bench(f"policy_scale ({n} rules)", lambda: pg.filter(0.3, ctx), iterations)
        results.append(r)
    return results


def bench_policy_overhead(iterations: int = 5_000) -> tuple[BenchResult, BenchResult]:
    """Compare bare Gate.filter() vs PolicyGate.filter() — isolate policy cost."""
    tools = _make_tools(20)
    policy = _make_policy(5)

    gate = Gate()
    gate.add_tools(tools)
    bare = bench("bare_filter (20 tools)", lambda: gate.filter(0.3), iterations)

    gate2 = Gate()
    gate2.add_tools(tools)
    pg = PolicyGate(gate2, policy)
    ctx = {"role": "dev"}
    with_policy = bench("policy_filter (20t, 5r)", lambda: pg.filter(0.3, ctx), iterations)

    return bare, with_policy
