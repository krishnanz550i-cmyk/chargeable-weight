"""
chargeable_weight: Calculate volumetric (dimensional) and chargeable weight
for air, courier, sea, road, and rail freight shipments.
"""

from .calculator import (
    calculate,
    calculate_consignment,
    WeightResult,
    ConsolidatedResult,
    UnsupportedUnitError,
    UnsupportedModeError,
    UnsupportedPresetError,
)
from .divisors import Mode, DEFAULT_DIVISORS, DIVISOR_PRESETS

__version__ = "0.1.0"

__all__ = [
    "calculate",
    "calculate_consignment",
    "WeightResult",
    "ConsolidatedResult",
    "Mode",
    "DEFAULT_DIVISORS",
    "DIVISOR_PRESETS",
    "UnsupportedUnitError",
    "UnsupportedModeError",
    "UnsupportedPresetError",
]
