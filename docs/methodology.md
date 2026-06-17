# Methodology Notes

## Objective

The objective of this workflow is to assess 15-minute city readiness in Large Housing Estates using network-based accessibility analysis. The project compares accessibility outcomes across five European cities and supports multi-category urban function analysis.

## Spatial Unit

The analysis uses H3 grid cells as a common spatial reference. H3 aggregation allows accessibility outputs from different cities to be compared in a consistent grid-based framework.

## Accessibility Logic

Accessibility is computed from travel-cost relationships between origin cells and destination opportunities. The general gravity-based model is:

```text
A_i = sum_j P_j * f(c_ij)
```

where `A_i` is the accessibility score at origin `i`, `P_j` is the potential of opportunity `j`, and `f(c_ij)` is a distance-decay or impedance function based on network travel cost.

## Impedance Functions

The modified workflow supports four impedance functions:

```text
Linear:      f(c) = 1 - c / c_max
Exponential: f(c) = exp(-(s / s_max) * (c / c_max))
Gaussian:    f(c) = exp(-((c / c_max)^2) / (s / s_max))
Power:       f(c) = (c / c_max)^(-s / s_max)
```

The Gaussian function is useful for modelling gradual distance decay where nearby opportunities receive stronger weight while farther opportunities contribute less.

## Multi-City Normalization

The five-city workflow merges city-specific GeoJSON outputs, harmonizes accessibility columns, fills null values, and prepares normalized indicators for cross-case comparison.

## Large Housing Estate Interpretation

The accessibility outputs can be interpreted to identify:

- well-served areas with strong multi-category access
- underserved grid cells within or near Large Housing Estates
- differences between local accessibility and broader city-level service structures
- spatial mismatch between residential density and everyday service access

