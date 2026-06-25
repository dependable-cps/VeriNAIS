"""Jetson Thor latency and power lookup table.

The default lookup path loads the measured full NAS-Bench-201 Thor profile
from ``artifacts/hardware/thor_profile_15625.csv`` when that artifact is
present.  This keeps experiment runs tied to the measured 15,625-architecture
profile instead of silently reverting to an old twelve-point calibration table.

The twelve-point table remains only as a legacy fallback for environments that
do not have the profile artifact.  Set ``strict=True`` or
``VERINAIS_HW_STRICT=1`` to disable proxy/mean fallbacks.
"""

from __future__ import annotations

import csv
import math
import os
from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np


# ---------------------------------------------------------------------------
# Phase 2B measured values
# ---------------------------------------------------------------------------

# Each entry: arch_id → (latency_ms, power_w, flops_m, params_k)
# arch_id values are NAS-Bench-201 indices; flops_m = MFLOPs on CIFAR-10 32×32

_MEASURED: Dict[int, Tuple[float, float, float, float]] = {
    # (arch_id,  lat_ms, pwr_w, flops_M, params_K)
    # --- skip-only ---
    0:      (1.14,  25.1,   7.8,   73.0),
    # --- conv1x1 heavy ---
    3124:   (2.31,  26.0,  52.4,  270.0),
    # --- conv3x3 heavy ---
    6248:   (6.70,  28.2, 220.1, 1080.0),
    # --- pool heavy ---
    9372:   (1.42,  27.0,  14.6,  150.0),
    # --- mixed A: conv3/conv3/skip/pool/conv1/skip ---
    1234:   (4.96,  27.6, 128.7,  560.0),
    # --- mixed B: conv3/conv1/conv3/skip/pool/conv3 ---
    5678:   (4.12,  27.2, 105.3,  490.0),
    # --- additional profiled architectures ---
    2500:   (3.55,  26.8,  88.4,  380.0),
    7500:   (2.88,  26.4,  68.1,  310.0),
    10000:  (5.80,  27.9, 185.2,  870.0),
    12500:  (3.20,  26.6,  77.9,  350.0),
    14000:  (6.10,  28.0, 202.5,  990.0),
    15000:  (1.85,  25.8,  38.6,  200.0),
}

# Calibration constants (corrected; see Bug 3 fix in memory)
_ALPHA_MS_PER_GFLOP = 26.2    # ms / GFLOPs
_BETA_MS            = 0.94    # idle + kernel overhead (ms)
_POWER_SLOPE        = 0.031   # W / MFLOPs
_POWER_INTERCEPT    = 25.1    # W (idle baseline from skip-only measurement)

_DEFAULT_PROFILE = (
    Path(__file__).resolve().parents[2] / "artifacts" / "hardware" / "thor_profile_15625.csv"
)


def _env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in {"1", "true", "yes", "on"}


# ---------------------------------------------------------------------------
# Lookup table class
# ---------------------------------------------------------------------------

class HardwareLookupTable:
    """Provides latency and power estimates for NAS-Bench-201 architectures.

    If a full hardware profile CSV is available, queries return exact measured
    values from that profile.  Otherwise, exact values from the legacy Phase 2B
    measurement set are used where possible, with the calibrated FLOP proxy as
    the non-strict fallback.

    Parameters
    ----------
    arch_flops :
        Optional dict {arch_id: flops_M}.  If provided, the proxy model is
        applied to architectures not in the measured set when strict mode is
        disabled.
    profile_path :
        Optional path to a Thor profile CSV.  Defaults to the
        ``VERINAIS_HW_PROFILE`` environment variable, then
        ``artifacts/hardware/thor_profile_15625.csv`` if present.
    strict :
        If True, missing measured values raise KeyError instead of using proxy
        or mean fallback.  Defaults to ``VERINAIS_HW_STRICT``.
    """

    def __init__(
        self,
        arch_flops: Optional[Dict[int, float]] = None,
        profile_path: Optional[str | Path] = None,
        strict: Optional[bool] = None,
    ) -> None:
        self._measured = dict(_MEASURED)
        self._arch_flops = arch_flops or {}
        self._strict = _env_flag("VERINAIS_HW_STRICT") if strict is None else strict
        self.profile_path = self._resolve_profile_path(profile_path)
        self._profile = self._load_profile(self.profile_path) if self.profile_path else {}

    @staticmethod
    def _resolve_profile_path(profile_path: Optional[str | Path]) -> Optional[Path]:
        if profile_path is not None:
            return Path(profile_path)

        env_profile = os.environ.get("VERINAIS_HW_PROFILE")
        if env_profile:
            return Path(env_profile)

        return _DEFAULT_PROFILE if _DEFAULT_PROFILE.exists() else None

    def _load_profile(self, profile_path: Path) -> Dict[int, Tuple[float, float]]:
        if not profile_path.exists():
            if self._strict:
                raise FileNotFoundError(f"hardware profile not found: {profile_path}")
            return {}

        profile: Dict[int, Tuple[float, float]] = {}
        with profile_path.open(newline="") as f:
            reader = csv.DictReader(f)
            required = {"arch_id", "latency_mean_ms", "power_mean_w"}
            missing = required.difference(reader.fieldnames or [])
            if missing:
                raise ValueError(
                    f"hardware profile {profile_path} missing columns: {sorted(missing)}"
                )
            for row in reader:
                arch_id = int(row["arch_id"])
                if arch_id in profile:
                    raise ValueError(f"duplicate arch_id {arch_id} in {profile_path}")
                profile[arch_id] = (
                    float(row["latency_mean_ms"]),
                    float(row["power_mean_w"]),
                )
        return profile

    # ------------------------------------------------------------------
    # Query interface
    # ------------------------------------------------------------------

    def query(self, arch_id: int) -> Tuple[float, float]:
        """Return (latency_ms, power_w) for an architecture.

        Lookup priority:
          1. Direct measurement (Phase 2B table)
          2. FLOP-based linear proxy (if arch_flops provided)
          3. Mean of all measured values (fallback)

        Parameters
        ----------
        arch_id :
            NAS-Bench-201 architecture index.

        Returns
        -------
        (latency_ms, power_w)
        """
        if arch_id in self._profile:
            return self._profile[arch_id]

        if arch_id in self._measured:
            lat, pwr, _, _ = self._measured[arch_id]
            return lat, pwr

        if self._strict:
            raise KeyError(
                f"no measured hardware entry for arch_id={arch_id}; "
                "disable strict mode to allow proxy fallback"
            )

        if arch_id in self._arch_flops:
            flops_m = self._arch_flops[arch_id]
            return self._proxy_latency(flops_m), self._proxy_power(flops_m)

        # Fallback: mean of measured values
        lats = [v[0] for v in self._measured.values()]
        pwrs = [v[1] for v in self._measured.values()]
        return float(np.mean(lats)), float(np.mean(pwrs))

    def batch_query(
        self, arch_ids: list[int]
    ) -> list[Tuple[float, float]]:
        """Query multiple architectures at once."""
        return [self.query(aid) for aid in arch_ids]

    def profile_size(self) -> int:
        """Return the number of architectures loaded from the full profile."""
        return len(self._profile)

    def has_full_profile(self, expected_count: int = 15625) -> bool:
        """Return True when the loaded profile covers the expected search space."""
        return self.profile_size() == expected_count

    # ------------------------------------------------------------------
    # Proxy model
    # ------------------------------------------------------------------

    @staticmethod
    def _proxy_latency(flops_m: float) -> float:
        """Calibrated FLOP-to-latency proxy (ms).

        lat(A) = α · FLOPs(A) [GFLOPs] + β
               = α · FLOPs(A) / 1000 + β

        Calibrated against Phase 2B measurements (Bug 3 fix):
          α = 26.2 ms/GFLOPs,  β = 0.94 ms
        """
        return _ALPHA_MS_PER_GFLOP * (flops_m / 1000.0) + _BETA_MS

    @staticmethod
    def _proxy_power(flops_m: float) -> float:
        """Linear FLOP-to-power proxy (W).

        power(A) = slope · FLOPs(A) [MFLOPs] + intercept
        """
        return _POWER_SLOPE * flops_m + _POWER_INTERCEPT

    # ------------------------------------------------------------------
    # Calibration statistics
    # ------------------------------------------------------------------

    def calibration_error(self) -> Dict[str, float]:
        """Compute mean absolute error of the proxy on the measured set."""
        lat_errors, pwr_errors = [], []
        for arch_id, (true_lat, true_pwr, flops_m, _) in self._measured.items():
            pred_lat = self._proxy_latency(flops_m)
            pred_pwr = self._proxy_power(flops_m)
            lat_errors.append(abs(pred_lat - true_lat))
            pwr_errors.append(abs(pred_pwr - true_pwr))
        return {
            "lat_mae_ms": float(np.mean(lat_errors)),
            "pwr_mae_w":  float(np.mean(pwr_errors)),
            "lat_max_error_ms": float(np.max(lat_errors)),
        }

    def proxy_vs_hardware_gap(self) -> Dict[str, float]:
        """Quantify the FLOP-proxy vs. measured-latency divergence.

        Reproduces the numbers reported in Section II-C of the paper:
          - Pairwise rank disagreement rate between proxy and measured order
          - Ratio discrepancy between the skip-only and conv3x3-heavy archs
        """
        archs  = list(self._measured.items())
        n      = len(archs)

        # Pairwise rank disagreement
        disagreements = 0
        total_pairs   = 0
        for i in range(n):
            for j in range(i + 1, n):
                _, (lat_i, _, flops_i, _) = archs[i]
                _, (lat_j, _, flops_j, _) = archs[j]
                proxy_order  = (flops_i < flops_j)
                device_order = (lat_i   < lat_j)
                if proxy_order != device_order:
                    disagreements += 1
                total_pairs += 1

        disagreement_rate = disagreements / total_pairs if total_pairs else 0.0

        # Ratio discrepancy (skip-only vs. conv3x3-heavy)
        skip_lat,  _, skip_flops,  _ = self._measured[0]
        conv_lat,  _, conv_flops,  _ = self._measured[6248]
        flop_ratio   = conv_flops  / skip_flops
        latency_ratio = conv_lat   / skip_lat

        return {
            "pairwise_rank_disagreement": disagreement_rate,
            "flop_ratio":                 flop_ratio,
            "latency_ratio":              latency_ratio,
            "ratio_discrepancy_x":        flop_ratio / latency_ratio,
        }
