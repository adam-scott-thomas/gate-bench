# gate-bench

[![status](https://img.shields.io/badge/status-v0.1.0-blue)]()
[![tests](https://img.shields.io/badge/tests-7_passing-brightgreen)]()
[![license](https://img.shields.io/badge/license-Apache_2.0-green)]()

> Performance benchmarks for Maelstrom Gate.

Measures filter latency, envelope throughput, and policy overhead across tool
counts (10/100/1000), mode zones, and rule counts (5/20/100). Produces the
numbers you put on the pitch deck — not vibes.

## Install

```bash
pip install gate-bench  # once published
# or from source:
pip install -e .[dev]
```

## Run

```bash
python -m gate_bench
```

Sample output:

```
[1] Gate-core filter + envelope
Scenario                                 Throughput       p50      p95      p99
--------------------------------------------------------------------------------
filter: normal (10 tools)                2.1M ops/s    0.4us    0.7us    1.1us
filter: crisis (100 tools)               340K ops/s    2.8us    3.4us    5.2us
envelope: build                          180K ops/s    5.1us    6.3us    8.9us
envelope: verify                         220K ops/s    4.2us    5.0us    7.1us

[2] Policy overhead (bare vs policy filter)
  Policy overhead: 3.2us per filter (p50)

[3] Policy rule scaling
  5 rules  ->  p99  4.1us
  20 rules ->  p99  8.7us
  100 rules -> p99 22.4us
```

Numbers are representative; your hardware varies.

## Scenarios

- **Core**: filter at 10/100/1000 tools, normal and crisis modes
- **Envelope**: HMAC-SHA256 build and verify throughput
- **Policy overhead**: bare filter vs policy-wrapped filter
- **Policy scaling**: 5, 20, 100 rules

## Programmatic use

```python
from gate_bench.scenarios import run_all
from gate_bench.runner import Result

results: list[Result] = run_all()
for r in results:
    print(r.name, r.p99_us, r.ops_per_sec)
```

## Tests

```bash
pytest tests/
```

7 tests verify the benchmark harness itself produces stable, sane numbers (a
benchmark that lies is worse than no benchmark).

## How it fits

Reference and sizing for [Maelstrom Gate](https://github.com/adam-scott-thomas/maelstrom-gate).
Depends on `maelstrom-gate`. Optional pair with `gate-policy`.

## License

Apache-2.0.
