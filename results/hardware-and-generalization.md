# Hardware and generalization results

## TransNAS-Bench-101 external validity check

| Quantity | Micro space | Macro space |
| --- | --- | --- |
| Architectures profiled | 4,096 | 3,256 |
| Minimum latency | 1.34 ms | 1.43 ms |
| Median latency | 4.14 ms | 2.58 ms |
| Maximum latency | 6.62 ms | 7.79 ms |
| Median energy | 136.9 mJ | 91.5 mJ |
| Median latency CV | 7.8 percent | 10.9 percent |
| Architectures under 5 ms | 3,360 | 3,209 |

This is a hardware-profile external validity check over the complete TransNAS-Bench-101 micro and macro spaces. It is not a full TransNAS search-loop run.

## Measurement uncertainty

| Quantity | Value |
| --- | --- |
| Full isolated sweep size | 15,625 architectures |
| Runs per architecture | 1,000 |
| Median latency CV | 2.75 percent |
| P95 latency CV | 4.60 percent |
| P99 latency CV | 5.59 percent |
| Median latency CI half width | 0.171 percent |
| P95 latency CI half width | 0.285 percent |
| Minimum selected post-CI latency slack | 0.070 ms |
| Thermal stress architecture count | 150 |
| Thermal stress median latency CV | 22.8 percent |
| Stress reference drift | minus 0.29 percent |
| Maximum stress temperature | 76 C |

## TensorRT backend sensitivity

| Quantity | Value |
| --- | --- |
| TensorRT subset size | 20 architectures |
| TensorRT FP16 latency range | 0.30 to 0.60 ms |
| Median eager over TensorRT latency ratio | 8.3 |
| TensorRT architectures under 5 ms | 20 of 20 |

The canonical manuscript measurements use PyTorch eager FP16. TensorRT is reported as a backend-sensitivity check.
