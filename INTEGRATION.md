# gate-bench — Integration Map

## Connections

| Component | How gate-bench connects |
|-----------|------------------------|
| gate-core | Benchmarks Gate.filter(), Tool registration, envelope building |
| gate-policy | Benchmarks PolicyGate.filter(), rule scaling, overhead measurement |
| gate-metrics | Could feed bench results as metrics (future) |
| gate-server | Could run benchmarks against live server (future) |
| CI/CD | Run `python -m gate_bench` in CI to catch performance regressions |

## Key Numbers (reference, will vary by hardware)

- **Filter (10 tools):** ~200K ops/s, <10us p99
- **Filter (100 tools):** ~28K ops/s, <70us p99
- **Envelope build:** ~100K ops/s, <35us p99
- **Policy overhead (5 rules):** ~15-30us additional per filter
- **Policy (100 rules):** scales linearly, still sub-millisecond
