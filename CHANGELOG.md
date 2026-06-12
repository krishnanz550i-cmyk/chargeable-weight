# Changelog

All notable changes to this project will be documented in this file.

## [0.1.0] - 2026-06-13

### Added
- Initial release.
- `calculate()` for single-package volumetric and chargeable weight
  across `air`, `courier`, `sea`, `road`, and `rail` modes.
- `calculate_consignment()` for multi-package consignment totals, with
  `per_piece` option for per-package chargeable weight summing.
- Unit conversion support for dimensions (`cm`, `m`, `mm`, `in`, `ft`)
  and weights (`kg`, `g`, `lb`, `oz`). Outputs always normalized to
  kilograms and cubic meters.
- Named divisor presets (`"a"` = 5000, `"b"` = 6000) and explicit
  `divisor=` override.
- Sea freight handled via CBM (cubic meters) x 1000 convention.
