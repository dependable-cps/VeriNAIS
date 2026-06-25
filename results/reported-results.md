# Reported results summary

This summary records the manuscript-level results currently backed by the internal result artifacts in the workspace.

## Main NAS-Bench-201 evaluation

| Quantity | Value |
| --- | --- |
| Search space size | 15,625 architectures |
| Datasets | CIFAR-10, CIFAR-100, ImageNet-16-120 |
| Search paradigms | NSGA-II, ENAS, LaMOO, Random Search |
| Gated constraint violation rate | 0 percent |
| Hypervolume improvement | 11 of 12 paradigm and dataset settings |
| Lower measured mJ per inference | 10 of 12 paradigm and dataset settings |
| Highest removed ungated latency violation rate | 87.6 percent |
| Highest removed energy-signal violation rate | 51.2 percent |
| Search-level accuracy change | within 2.0 percentage points |
| Monitoring overhead | 0.070 to 0.072 ms per candidate |

## Deployment-facing measurements

| Quantity | Value |
| --- | --- |
| Canonical profiling backend | PyTorch eager FP16 |
| Full Jetson Thor profile | 15,625 NAS-Bench-201 architectures |
| Worst selected gated deployment latency | 4.93 ms |
| ENAS gated energy | 91.3 mJ |
| ENAS ungated energy | 147.8 mJ |
| ENAS energy reduction | 38.2 percent |

## Initialization and baselines

| Quantity | Value |
| --- | --- |
| Feasible initialization trials | 100,000 |
| Naive random population pass rate | 0.0 percent |
| Resource-feasible pool | 1,911 architectures |
| Resource-feasible pool share | 12.3 percent |
| Prefiltered population pass rate | 6.07 percent |
| Expected prefiltered attempts | 16.5 |
| Resource plus diversity feasible pool | 587 architectures |
| Resource plus diversity share | 3.8 percent |
| Static constrained best accuracy | 0.935 |
| Static constrained latency | 4.42 ms |

## Result source notes

These numbers are drawn from the current internal result ledger and synchronized manuscript values. The public package intentionally stores this summary in Markdown rather than shipping the raw JSON and CSV artifacts.
