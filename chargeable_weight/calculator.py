"""
Core calculation logic for volumetric (dimensional) and chargeable weight.
"""

from dataclasses import dataclass
from typing import Optional, List

from .divisors import (
    Mode,
    DEFAULT_DIVISORS,
    DIVISOR_PRESETS,
    SEA_CBM_TO_KG,
    LENGTH_TO_CM,
    WEIGHT_TO_KG,
)


class UnsupportedUnitError(ValueError):
    """Raised when an unrecognized unit is supplied."""


class UnsupportedModeError(ValueError):
    """Raised when an unrecognized transport mode is supplied."""


class UnsupportedPresetError(ValueError):
    """Raised when an unrecognized divisor preset is supplied."""


@dataclass
class WeightResult:
    """Result of a chargeable weight calculation for a single package."""

    actual_weight_kg: float
    volumetric_weight_kg: float
    chargeable_weight_kg: float
    basis: str  # "actual" or "volumetric"
    volume_m3: float
    mode: str
    divisor: Optional[float] = None  # None for sea (CBM-based)

    def to_dict(self) -> dict:
        return {
            "actual_weight_kg": round(self.actual_weight_kg, 6),
            "volumetric_weight_kg": round(self.volumetric_weight_kg, 6),
            "chargeable_weight_kg": round(self.chargeable_weight_kg, 6),
            "basis": self.basis,
            "volume_m3": round(self.volume_m3, 6),
            "mode": self.mode,
            "divisor": self.divisor,
        }


@dataclass
class ConsolidatedResult:
    """Result of a chargeable weight calculation across multiple packages."""

    packages: List[WeightResult]
    total_actual_weight_kg: float
    total_volumetric_weight_kg: float
    total_chargeable_weight_kg: float
    basis: str
    mode: str
    per_piece: bool

    def to_dict(self) -> dict:
        return {
            "packages": [p.to_dict() for p in self.packages],
            "total_actual_weight_kg": round(self.total_actual_weight_kg, 6),
            "total_volumetric_weight_kg": round(self.total_volumetric_weight_kg, 6),
            "total_chargeable_weight_kg": round(self.total_chargeable_weight_kg, 6),
            "basis": self.basis,
            "mode": self.mode,
            "per_piece": self.per_piece,
        }


def _to_cm(value: float, unit: str) -> float:
    unit = unit.lower()
    if unit not in LENGTH_TO_CM:
        raise UnsupportedUnitError(
            f"Unsupported length unit '{unit}'. "
            f"Supported units: {sorted(LENGTH_TO_CM)}"
        )
    return value * LENGTH_TO_CM[unit]


def _to_kg(value: float, unit: str) -> float:
    unit = unit.lower()
    if unit not in WEIGHT_TO_KG:
        raise UnsupportedUnitError(
            f"Unsupported weight unit '{unit}'. "
            f"Supported units: {sorted(WEIGHT_TO_KG)}"
        )
    return value * WEIGHT_TO_KG[unit]


def _resolve_mode(mode) -> Mode:
    if isinstance(mode, Mode):
        return mode
    try:
        return Mode(str(mode).lower())
    except ValueError:
        raise UnsupportedModeError(
            f"Unsupported mode '{mode}'. "
            f"Supported modes: {[m.value for m in Mode]}"
        )


def _resolve_divisor(
    mode: Mode, divisor_preset: Optional[str], divisor: Optional[float]
) -> Optional[float]:
    """Resolve the divisor to use, following precedence:
    explicit divisor > named preset > mode default.
    Returns None for SEA mode (CBM-based, no divisor applies).
    """
    if mode == Mode.SEA:
        return None

    if divisor is not None:
        return divisor

    if divisor_preset is not None:
        key = divisor_preset.lower()
        if key not in DIVISOR_PRESETS:
            raise UnsupportedPresetError(
                f"Unsupported divisor_preset '{divisor_preset}'. "
                f"Supported presets: {sorted(DIVISOR_PRESETS)}"
            )
        return DIVISOR_PRESETS[key]

    return DEFAULT_DIVISORS[mode]


def calculate(
    length: float,
    width: float,
    height: float,
    actual_weight: float,
    mode,
    unit: str = "cm",
    weight_unit: str = "kg",
    divisor_preset: Optional[str] = None,
    divisor: Optional[float] = None,
) -> WeightResult:
    """
    Calculate volumetric and chargeable weight for a single package.

    Args:
        length, width, height: Package dimensions.
        actual_weight: Physical (scale) weight of the package.
        mode: Transport mode - "air", "courier", "sea", "road", or "rail"
              (or a Mode enum value).
        unit: Unit for dimensions. One of "cm", "m", "mm", "in", "ft".
              Default "cm".
        weight_unit: Unit for actual_weight. One of "kg", "g", "lb", "oz".
              Default "kg".
        divisor_preset: Optional named divisor preset ("a" = 5000,
              "b" = 6000) to use instead of the mode default. These are
              generic labels for two widely-used divisor values in the
              freight/parcel industry - they are not tied to any specific
              carrier. Ignored for sea mode.
        divisor: Optional explicit divisor (cm^3 per kg) overriding both
              the preset and mode default. Ignored for sea mode.

    Returns:
        WeightResult with actual, volumetric, and chargeable weights in kg,
        plus the basis ("actual" or "volumetric") used for billing.

    Notes:
        - For sea freight, volumetric weight is derived from CBM
          (cubic meters) x 1000, following the common "1 CBM = 1000 kg"
          weight-or-measurement (W/M) convention. Some carriers use
          different ratios or apply this only above certain thresholds.
        - Divisors of 5000 and 6000 (presets "a" and "b") are both widely
          used across the freight and parcel industry for different
          modes, services, and regions. Always confirm the applicable
          divisor with your specific carrier or contract for
          billing-critical calculations.
    """
    resolved_mode = _resolve_mode(mode)

    if length <= 0 or width <= 0 or height <= 0:
        raise ValueError("Dimensions must be positive numbers.")
    if actual_weight < 0:
        raise ValueError("actual_weight must be non-negative.")

    length_cm = _to_cm(length, unit)
    width_cm = _to_cm(width, unit)
    height_cm = _to_cm(height, unit)
    actual_weight_kg = _to_kg(actual_weight, weight_unit)

    volume_cm3 = length_cm * width_cm * height_cm
    volume_m3 = volume_cm3 / 1_000_000

    resolved_divisor = _resolve_divisor(resolved_mode, divisor_preset, divisor)

    if resolved_mode == Mode.SEA:
        volumetric_weight_kg = volume_m3 * SEA_CBM_TO_KG
    else:
        volumetric_weight_kg = volume_cm3 / resolved_divisor

    chargeable_weight_kg = max(actual_weight_kg, volumetric_weight_kg)
    basis = "volumetric" if volumetric_weight_kg > actual_weight_kg else "actual"

    return WeightResult(
        actual_weight_kg=actual_weight_kg,
        volumetric_weight_kg=volumetric_weight_kg,
        chargeable_weight_kg=chargeable_weight_kg,
        basis=basis,
        volume_m3=volume_m3,
        mode=resolved_mode.value,
        divisor=resolved_divisor,
    )


def calculate_consignment(
    packages: List[dict],
    mode,
    unit: str = "cm",
    weight_unit: str = "kg",
    divisor_preset: Optional[str] = None,
    divisor: Optional[float] = None,
    per_piece: bool = False,
) -> ConsolidatedResult:
    """
    Calculate chargeable weight across multiple packages in a consignment.

    Args:
        packages: List of dicts, each with keys "length", "width", "height",
              "actual_weight", and optionally "quantity" (default 1).
              Dimensions/weights are interpreted using the shared `unit`
              and `weight_unit` arguments unless overridden per-package
              with "unit" / "weight_unit" keys.
        mode, unit, weight_unit, divisor_preset, divisor: See `calculate()`.
        per_piece: If True, chargeable weight is computed per package
              (actual vs volumetric compared individually, then summed -
              a convention some couriers use). If False (default), totals
              of actual and volumetric weight are summed separately first,
              and chargeable weight is the max of the two totals.

    Returns:
        ConsolidatedResult with per-package results and consignment totals.
    """
    if not packages:
        raise ValueError("packages list must not be empty.")

    results: List[WeightResult] = []

    for pkg in packages:
        quantity = pkg.get("quantity", 1)
        if quantity <= 0:
            raise ValueError("quantity must be a positive integer.")

        pkg_unit = pkg.get("unit", unit)
        pkg_weight_unit = pkg.get("weight_unit", weight_unit)

        result = calculate(
            length=pkg["length"],
            width=pkg["width"],
            height=pkg["height"],
            actual_weight=pkg["actual_weight"],
            mode=mode,
            unit=pkg_unit,
            weight_unit=pkg_weight_unit,
            divisor_preset=divisor_preset,
            divisor=divisor,
        )

        for _ in range(quantity):
            results.append(result)

    total_actual = sum(r.actual_weight_kg for r in results)
    total_volumetric = sum(r.volumetric_weight_kg for r in results)

    if per_piece:
        total_chargeable = sum(r.chargeable_weight_kg for r in results)
    else:
        total_chargeable = max(total_actual, total_volumetric)

    overall_basis = "volumetric" if total_volumetric > total_actual else "actual"

    return ConsolidatedResult(
        packages=results,
        total_actual_weight_kg=total_actual,
        total_volumetric_weight_kg=total_volumetric,
        total_chargeable_weight_kg=total_chargeable,
        basis=overall_basis,
        mode=_resolve_mode(mode).value,
        per_piece=per_piece,
    )
