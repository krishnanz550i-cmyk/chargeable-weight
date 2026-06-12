"""
Volumetric (dimensional) weight divisors and conversion factors.

Divisors represent cubic cm per kg.
Volumetric weight = volume / divisor.

Sea freight is handled differently: chargeable weight is typically based
on CBM (cubic meters), with 1 CBM commonly treated as equivalent to
1000 kg (i.e. volume_m3 * 1000 -> kg), under a "weight or measurement"
(W/M) basis.

Common divisor values seen across the freight and parcel industry:
- 5000: a widely-used divisor for parcel/express-style shipments
- 6000: a widely-used divisor for general air cargo
- Road/rail freight commonly uses 3000-5000 depending on region and mode

These values vary by carrier, service level, region, and contract terms.
Always confirm the applicable divisor with your specific carrier for
billing-critical calculations.
"""

from enum import Enum


class Mode(str, Enum):
    AIR = "air"
    COURIER = "courier"
    SEA = "sea"
    ROAD = "road"
    RAIL = "rail"


# Default divisors in cm^3 per kg, applied as: volumetric_weight_kg = volume_cm3 / divisor
# SEA mode is handled separately via CBM calculation (see calculator.py)
DEFAULT_DIVISORS = {
    Mode.AIR: 6000,
    Mode.COURIER: 5000,
    Mode.ROAD: 3000,
    Mode.RAIL: 3000,
    # Mode.SEA intentionally omitted - handled via CBM x 1000
}

# Named divisor presets, for users who want to refer to common values by
# label rather than remembering raw numbers. These are generic industry
# conventions, not tied to any specific carrier - always confirm the
# applicable value with your own carrier or contract.
DIVISOR_PRESETS = {
    "a": 5000,
    "b": 6000,
}

# Sea freight: 1 cubic meter (CBM) is conventionally treated as
# equivalent to 1000 kg for chargeable weight purposes (the "W/M" -
# weight or measurement - basis many ocean carriers use as a reference).
SEA_CBM_TO_KG = 1000

# Length unit conversions to centimeters
LENGTH_TO_CM = {
    "cm": 1.0,
    "m": 100.0,
    "mm": 0.1,
    "in": 2.54,
    "ft": 30.48,
}

# Weight unit conversions to kilograms
WEIGHT_TO_KG = {
    "kg": 1.0,
    "g": 0.001,
    "lb": 0.45359237,
    "oz": 0.0283495231,
}
