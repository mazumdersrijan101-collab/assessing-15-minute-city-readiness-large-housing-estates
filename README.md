# Assessing the 15-Minute City Readiness of Large Housing Estates

This repository contains code and supporting material for assessing the 15-minute city readiness of Large Housing Estates (LHEs) across five European cities. The workflow adapts and extends GOAT (Geo Open Accessibility Tool) accessibility-analysis components for a comparative, H3-grid-based urban accessibility study.

The project focuses on network-based accessibility rather than simple Euclidean distance. It uses travel-cost matrices, gravity-based accessibility modeling, distance-decay functions, H3 spatial aggregation, and post-processing scripts for multi-city comparison.

## Research Context

Large Housing Estates are often planned with strong internal structure but uneven access to everyday services. This project evaluates how well selected LHE areas support the 15-minute city concept by measuring access to key urban functions such as education, commerce, health, working, living, and entertainment.

The workflow is designed for comparative analysis across five European case-study cities. It supports accessibility heatmap generation, GOAT-based routing/accessibility calculations, and normalized cross-city comparison.

## Main Contributions

- Adapted GOAT heatmap and accessibility modules for research-specific accessibility analysis
- Gravity-based accessibility scoring with configurable impedance functions
- H3-grid-based spatial aggregation for comparable accessibility surfaces
- QGIS Processing tools for joining heatmap outputs to H3 grids
- Multi-city normalization workflow for comparing accessibility outputs
- Test scripts for validating gravity, impedance, closest-average, and connectivity logic

## Methodological Overview

The workflow follows five main stages:

1. Prepare origin and destination datasets for each city.
2. Generate travel-cost matrices using modified GOAT routing/accessibility logic.
3. Calculate accessibility indicators using gravity-based and closest-average models.
4. Join accessibility results to an H3 reference grid.
5. Normalize and compare accessibility outputs across five cities.

The gravity-based accessibility model follows the general structure:

```text
A_i = sum_j P_j * f(c_ij)
```

where:

- `A_i` is the accessibility score for origin cell `i`
- `P_j` is the opportunity potential at destination `j`
- `c_ij` is the network travel cost between origin `i` and destination `j`
- `f(c_ij)` is the impedance or distance-decay function

Implemented impedance functions include:

```text
Linear:      f(c) = 1 - c / c_max
Exponential: f(c) = exp(-(s / s_max) * (c / c_max))
Gaussian:    f(c) = exp(-((c / c_max)^2) / (s / s_max))
Power:       f(c) = (c / c_max)^(-s / s_max)
```

## Repository Structure

```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── CITATION.cff
├── LICENSE
├── docs/
│   └── methodology.md
├── figures/
│   ├── accessibility_heatmap.png
│   └── gravity_based_accessibility_result.png
├── src/
│   ├── goat_modified/
│   │   ├── closest_average.py
│   │   ├── gravity.py
│   │   ├── heatmap.py
│   │   └── travel_cost_matrix.py
│   └── qgis_processing/
│       ├── accessibility_normalization_5_cities.py
│       └── h3_heatmap_grid_join.py
└── tests/
    └── test_heatmap.py
```

## Code Description

### `src/goat_modified/`

Contains adapted GOAT-related modules used for accessibility computation:

- `travel_cost_matrix.py`: computes many-to-many travel costs between origins and destinations using a local routing backend.
- `gravity.py`: computes gravity-based accessibility scores using opportunity potential, travel cost, maximum cost thresholds, and impedance functions.
- `closest_average.py`: computes closest-average accessibility based on the nearest destinations within cost thresholds.
- `heatmap.py`: defines schemas and parameters for heatmap accessibility tools.

### `src/qgis_processing/`

Contains QGIS/GeoPandas processing scripts:

- `h3_heatmap_grid_join.py`: joins GOAT heatmap outputs to a base H3 grid.
- `accessibility_normalization_5_cities.py`: merges and normalizes multi-city accessibility outputs for comparison.

### `tests/`

Contains validation tests for:

- impedance formulas
- gravity accessibility scoring
- closest-average accessibility
- connectivity logic

## Requirements

This repository contains research code that depends on GOAT-specific modules and QGIS Processing APIs. A complete run requires a configured GOAT development/runtime environment.

General Python dependencies are listed in `requirements.txt`.

Core environment requirements:

- Python 3.10+
- GeoPandas
- pandas
- pytest
- QGIS with Python bindings, for QGIS Processing scripts
- GOAT / `goatlib` environment for modified GOAT modules
- Local routing backend used by GOAT travel-cost matrix tools

## Installation

Create and activate a Python environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

On macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install general Python dependencies:

```bash
pip install -r requirements.txt
```

For full GOAT execution, place or integrate the modified modules inside the relevant GOAT development environment where `goatlib` and the routing backend are available.

## Typical Workflow

1. Prepare city-level origin grids and opportunity layers.
2. Generate or load OD travel-cost matrices.
3. Run modified GOAT accessibility tools for each opportunity category.
4. Export accessibility heatmap outputs.
5. Use `h3_heatmap_grid_join.py` to join heatmap values to a base H3 grid.
6. Use `accessibility_normalization_5_cities.py` to harmonize outputs across cities.
7. Compare results across LHE case-study areas.

## Figures

Example accessibility visualizations are stored in `figures/`.

## Attribution

This project uses and modifies components from GOAT (Geo Open Accessibility Tool), an open-source WebGIS/accessibility platform by Plan4Better and contributors. GOAT is published as a GPL-3.0 licensed project. The adapted files in this repository are shared for academic and research transparency.

## Author

Srijan Mazumder

## Suggested Citation

If you use or refer to this repository, please cite it as:

```text
Mazumder, S. (2026). Assessing the 15-Minute City Readiness of Large Housing Estates: Modified GOAT-based accessibility workflow for five European cities.
```

