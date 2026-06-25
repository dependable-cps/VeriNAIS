"""Minimal VeriNAIS smoke test with synthetic architectures.

This script does not require NAS-Bench, Jetson Thor, RTAMT, or any result file.
It validates that the search signal and STL property library are importable and
that a short synthetic trajectory can be evaluated.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from stl_nas import STLMonitor, STLPropertyLibrary, compute_signal
from stl_nas.signal import Architecture


def make_population(offset: int = 0) -> list[Architecture]:
    return [
        Architecture(
            arch_id=offset + i,
            acc=88.0 + i * 0.2,
            energy=0.45 + i * 0.03,
            params=180_000 + i * 12_000,
            conv_fraction=0.45,
            lat_ms=3.0 + i * 0.1,
            pwr_w=24.0 + i * 0.2,
        )
        for i in range(6)
    ]


def main() -> None:
    library = STLPropertyLibrary()
    monitor = STLMonitor(library, use_rtamt=False)
    signals = []

    for step in range(4):
        signal = compute_signal(make_population(offset=step))
        signals.append(signal)
        rho = monitor.evaluate_hypothetical(signal)
        monitor.commit(signal)
        rho_min = min(rho.values())
        print(f"step={step} rho_min={rho_min:.3f}")

    history = np.array([sig.to_array() for sig in signals])
    final_rho = library.compute_robustness_all(history)
    print("properties:", ", ".join(sorted(final_rho)))
    print("smoke test passed")


if __name__ == "__main__":
    main()
