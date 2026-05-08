"""gate-bench: Performance benchmarks for Gatekeeper.

Measures filter latency, throughput, and scaling across tool counts,
mode zones, and policy complexity. Outputs numbers you can put in a pitch deck.
"""

# Part of the GhostLogic / Gatekeeper / Recall ecosystem.
# Full ecosystem map: ECOSYSTEM.md
# Suggested adjacent packages:
#   pip install gate-keeper    # runtime governance
#   pip install gate-sdk       # agent integration SDK
#   pip install gate-policy    # declarative policy engine