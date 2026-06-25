# VeriNAIS

Reference implementation for **VeriNAIS**, a Signal Temporal Logic-guided neural architecture search framework for safe edge AI systems.

This repository contains the implementation only. It intentionally does not include paper result artifacts, raw telemetry traces, benchmark datasets, generated tables, JSON files, or CSV files. Running the experiments locally will generate those files under ignored output directories.

## What Is Included

- `stl_nas/` implements the STL property library, online monitor, search signal, and gatekeeper.
- `stl_nas/algorithms/` contains reference wrappers for NSGA-II, ENAS, LaMOO, and random search.
- `data/` contains dataset and NAS-Bench-201 loader utilities.
- `hardware/` contains the target-device lookup interface and optional Jetson measurement harness.
- `experiments/` contains entry points for NAS runs, property ablations, and deployment checks.
- `examples/smoke_reference.py` runs a dependency-light synthetic smoke test.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

For benchmark-table experiments, install the dependencies in `requirements.txt` and download the NAS-Bench-201 / NATS-Bench TSS file from the official NATS-Bench repository. The benchmark file is large and is not included here.

## Quick Smoke Test

```bash
python examples/smoke_reference.py
```

This test constructs a small synthetic architecture population, computes the VeriNAIS search signal, and evaluates the STL property library without requiring NAS-Bench, Jetson Thor, or any paper result artifact.

## Running A Search

After installing dependencies and placing the NATS-Bench TSS file at `data/nasbench201/NATS-tss-v1_0-3ffb9.pickle.pbz2`, run the search command below.

```bash
python experiments/run_nas.py \
  --paradigm nsga2 \
  --dataset cifar10 \
  --gated \
  --trials 1 \
  --T 50 \
  --output results/
```

Outputs are written to `results/`, which is ignored by git.

## Hardware Profiles

VeriNAIS separates the STL monitor from the target device. To run against a measured target-device profile, set the environment variables below.

```bash
export VERINAIS_HW_PROFILE=/path/to/your/device_profile.csv
export VERINAIS_HW_STRICT=1
```

The profile must contain `arch_id`, `latency_mean_ms`, and `power_mean_w` columns. If no profile is provided, the lookup table falls back to a small built-in calibration set for code-level testing only.

## Jetson Measurement Harness

`hardware/measure_harness.py` is a reference harness for on-device measurement. It requires a Jetson environment, CUDA-enabled PyTorch, the NAS-Bench-201 model construction code, and optional TensorRT tooling for backend-sensitivity experiments.

## Artifact Policy

This reference implementation does not ship manuscript result files. The TCAD paper results were produced from measured device profiles and generated analysis artifacts in the authors' internal experiment workspace. To keep this public repository lightweight and reviewable, those outputs are regenerated locally by the scripts rather than stored here.
