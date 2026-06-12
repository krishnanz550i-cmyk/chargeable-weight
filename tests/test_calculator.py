import pytest

from chargeable_weight import (
    calculate,
    calculate_consignment,
    Mode,
    UnsupportedUnitError,
    UnsupportedModeError,
    UnsupportedPresetError,
)


# ---------------------------------------------------------------------------
# Basic single-package calculations
# ---------------------------------------------------------------------------

def test_air_volumetric_basis():
    # 50 x 40 x 40 cm = 80000 cm3 / 6000 = 13.33 kg volumetric
    result = calculate(
        length=50, width=40, height=40,
        actual_weight=10, mode="air",
    )
    assert result.volume_m3 == pytest.approx(0.08)
    assert result.volumetric_weight_kg == pytest.approx(80000 / 6000)
    assert result.chargeable_weight_kg == pytest.approx(80000 / 6000)
    assert result.basis == "volumetric"
    assert result.divisor == 6000


def test_air_actual_basis_when_dense():
    # Same dimensions, but actual weight exceeds volumetric weight
    result = calculate(
        length=50, width=40, height=40,
        actual_weight=20, mode="air",
    )
    assert result.actual_weight_kg == 20
    assert result.volumetric_weight_kg == pytest.approx(80000 / 6000)
    assert result.chargeable_weight_kg == 20
    assert result.basis == "actual"


def test_courier_divisor_5000():
    # 60 x 40 x 40 cm = 96000 cm3 / 5000 = 19.2 kg
    result = calculate(
        length=60, width=40, height=40,
        actual_weight=18, mode="courier",
    )
    assert result.volumetric_weight_kg == pytest.approx(19.2)
    assert result.chargeable_weight_kg == pytest.approx(19.2)
    assert result.basis == "volumetric"
    assert result.divisor == 5000


def test_sea_cbm_basis():
    # 1m x 1m x 1m = 1 CBM -> 1000 kg equivalent
    result = calculate(
        length=1, width=1, height=1, unit="m",
        actual_weight=500, mode="sea",
    )
    assert result.volume_m3 == pytest.approx(1.0)
    assert result.volumetric_weight_kg == pytest.approx(1000)
    assert result.chargeable_weight_kg == pytest.approx(1000)
    assert result.basis == "volumetric"
    assert result.divisor is None


def test_road_default_divisor():
    result = calculate(
        length=100, width=50, height=50,
        actual_weight=50, mode="road",
    )
    # 250000 cm3 / 3000 = 83.33 kg
    assert result.volumetric_weight_kg == pytest.approx(250000 / 3000)
    assert result.divisor == 3000


def test_rail_default_divisor():
    result = calculate(
        length=100, width=50, height=50,
        actual_weight=50, mode="rail",
    )
    assert result.divisor == 3000


# ---------------------------------------------------------------------------
# Carrier overrides and explicit divisors
# ---------------------------------------------------------------------------

def test_preset_a_overrides_air_default():
    # Air mode default is 6000, but preset "a" (5000) overrides it
    result = calculate(
        length=60, width=40, height=40,
        actual_weight=10, mode="air", divisor_preset="a",
    )
    assert result.divisor == 5000
    assert result.volumetric_weight_kg == pytest.approx(96000 / 5000)


def test_preset_b_overrides_courier_default():
    # Courier mode default is 5000, but preset "b" (6000) overrides it
    result = calculate(
        length=60, width=40, height=40,
        actual_weight=10, mode="courier", divisor_preset="b",
    )
    assert result.divisor == 6000


def test_explicit_divisor_overrides_preset():
    result = calculate(
        length=60, width=40, height=40,
        actual_weight=10, mode="air", divisor_preset="a", divisor=4000,
    )
    assert result.divisor == 4000


def test_preset_ignored_for_sea():
    result = calculate(
        length=1, width=1, height=1, unit="m",
        actual_weight=10, mode="sea", divisor_preset="a",
    )
    assert result.divisor is None


def test_unsupported_preset_raises():
    with pytest.raises(UnsupportedPresetError):
        calculate(
            length=10, width=10, height=10,
            actual_weight=1, mode="air", divisor_preset="c",
        )


# ---------------------------------------------------------------------------
# Unit conversions
# ---------------------------------------------------------------------------

def test_dimensions_in_meters():
    # 0.5m x 0.4m x 0.4m == 50cm x 40cm x 40cm
    result_m = calculate(
        length=0.5, width=0.4, height=0.4, unit="m",
        actual_weight=10, mode="air",
    )
    result_cm = calculate(
        length=50, width=40, height=40, unit="cm",
        actual_weight=10, mode="air",
    )
    assert result_m.volumetric_weight_kg == pytest.approx(result_cm.volumetric_weight_kg)


def test_dimensions_in_inches():
    result_in = calculate(
        length=10, width=10, height=10, unit="in",
        actual_weight=1, mode="air",
    )
    cm_val = 10 * 2.54
    result_cm = calculate(
        length=cm_val, width=cm_val, height=cm_val, unit="cm",
        actual_weight=1, mode="air",
    )
    assert result_in.volumetric_weight_kg == pytest.approx(result_cm.volumetric_weight_kg)


def test_output_always_normalized_to_kg_and_m3():
    # Same physical package described in cm/kg vs in/lb - outputs should
    # match in kg and m3 regardless of input unit system.
    result_cm_kg = calculate(
        length=50, width=40, height=40, unit="cm",
        actual_weight=10, weight_unit="kg", mode="air",
    )
    result_in_lb = calculate(
        length=50 / 2.54, width=40 / 2.54, height=40 / 2.54, unit="in",
        actual_weight=10 / 0.45359237, weight_unit="lb", mode="air",
    )
    assert result_cm_kg.actual_weight_kg == pytest.approx(result_in_lb.actual_weight_kg)
    assert result_cm_kg.volumetric_weight_kg == pytest.approx(result_in_lb.volumetric_weight_kg)
    assert result_cm_kg.volume_m3 == pytest.approx(result_in_lb.volume_m3)


def test_weight_in_pounds():
    result = calculate(
        length=50, width=40, height=40,
        actual_weight=22, weight_unit="lb", mode="air",
    )
    assert result.actual_weight_kg == pytest.approx(22 * 0.45359237)


def test_unsupported_length_unit_raises():
    with pytest.raises(UnsupportedUnitError):
        calculate(length=10, width=10, height=10, actual_weight=1, mode="air", unit="furlongs")


def test_unsupported_weight_unit_raises():
    with pytest.raises(UnsupportedUnitError):
        calculate(length=10, width=10, height=10, actual_weight=1, mode="air", weight_unit="stone")


def test_unsupported_mode_raises():
    with pytest.raises(UnsupportedModeError):
        calculate(length=10, width=10, height=10, actual_weight=1, mode="teleport")


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------

def test_zero_dimension_raises():
    with pytest.raises(ValueError):
        calculate(length=0, width=10, height=10, actual_weight=1, mode="air")


def test_negative_weight_raises():
    with pytest.raises(ValueError):
        calculate(length=10, width=10, height=10, actual_weight=-1, mode="air")


# ---------------------------------------------------------------------------
# Consignment (multi-package) calculations
# ---------------------------------------------------------------------------

def test_consignment_totals_basis():
    packages = [
        {"length": 50, "width": 40, "height": 40, "actual_weight": 10},
        {"length": 60, "width": 40, "height": 40, "actual_weight": 25},
    ]
    result = calculate_consignment(packages, mode="air")

    pkg1_vol = (50 * 40 * 40) / 6000
    pkg2_vol = (60 * 40 * 40) / 6000

    assert result.total_actual_weight_kg == pytest.approx(10 + 25)
    assert result.total_volumetric_weight_kg == pytest.approx(pkg1_vol + pkg2_vol)
    expected_total = max(10 + 25, pkg1_vol + pkg2_vol)
    assert result.total_chargeable_weight_kg == pytest.approx(expected_total)
    assert len(result.packages) == 2


def test_consignment_with_quantity():
    packages = [
        {"length": 50, "width": 40, "height": 40, "actual_weight": 10, "quantity": 3},
    ]
    result = calculate_consignment(packages, mode="air")
    assert len(result.packages) == 3
    assert result.total_actual_weight_kg == pytest.approx(30)


def test_consignment_per_piece_basis():
    # Package 1: dense (actual > volumetric) -> chargeable = actual
    # Package 2: light (volumetric > actual) -> chargeable = volumetric
    packages = [
        {"length": 10, "width": 10, "height": 10, "actual_weight": 50},   # tiny but heavy
        {"length": 100, "width": 100, "height": 100, "actual_weight": 1},  # huge but light
    ]
    result_per_piece = calculate_consignment(packages, mode="air", per_piece=True)
    result_total = calculate_consignment(packages, mode="air", per_piece=False)

    pkg1_vol = (10 * 10 * 10) / 6000
    pkg2_vol = (100 * 100 * 100) / 6000

    expected_per_piece = max(50, pkg1_vol) + max(1, pkg2_vol)
    expected_total = max(50 + 1, pkg1_vol + pkg2_vol)

    assert result_per_piece.total_chargeable_weight_kg == pytest.approx(expected_per_piece)
    assert result_total.total_chargeable_weight_kg == pytest.approx(expected_total)
    # per-piece should be >= total basis (sum of maxes >= max of sums)
    assert result_per_piece.total_chargeable_weight_kg >= result_total.total_chargeable_weight_kg


def test_consignment_empty_raises():
    with pytest.raises(ValueError):
        calculate_consignment([], mode="air")


def test_consignment_per_package_unit_override():
    packages = [
        {"length": 0.5, "width": 0.4, "height": 0.4, "actual_weight": 10, "unit": "m"},
        {"length": 50, "width": 40, "height": 40, "actual_weight": 10, "unit": "cm"},
    ]
    result = calculate_consignment(packages, mode="air")
    assert result.packages[0].volumetric_weight_kg == pytest.approx(
        result.packages[1].volumetric_weight_kg
    )


# ---------------------------------------------------------------------------
# to_dict serialization
# ---------------------------------------------------------------------------

def test_weight_result_to_dict():
    result = calculate(length=50, width=40, height=40, actual_weight=10, mode="air")
    d = result.to_dict()
    assert set(d.keys()) == {
        "actual_weight_kg", "volumetric_weight_kg", "chargeable_weight_kg",
        "basis", "volume_m3", "mode", "divisor",
    }


def test_consolidated_result_to_dict():
    packages = [{"length": 50, "width": 40, "height": 40, "actual_weight": 10}]
    result = calculate_consignment(packages, mode="air")
    d = result.to_dict()
    assert "packages" in d
    assert isinstance(d["packages"], list)
