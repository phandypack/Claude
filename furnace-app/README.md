# Furnace Heat Loss Calculator

Interactive Streamlit application for calculating heat losses and efficiency for industrial furnaces used in FeS (Iron Sulfide) production.

## Overview

This calculator analyzes furnace performance across five different heating methods:
1. **Laser Furnace** - High-precision laser heating with direct energy absorption
2. **Resistive-Radiative Furnace** - Electric resistance heaters radiating heat to the material
3. **Electric Arc Furnace** - High-voltage arc creating extreme temperatures
4. **Induction Furnace** - Electromagnetic induction for conductive materials
5. **Plasma Furnace** - Ionized gas at extreme temperatures

For each method, the calculator computes:
- Radiative heat losses (Stefan-Boltzmann law)
- Conductive heat losses through walls
- Convective losses (where applicable)
- Overall system efficiency (generation × absorption × furnace efficiency)

## Installation

```bash
pip install -r requirements.txt
```

### Requirements
- Python 3.7+
- streamlit>=1.12.0
- pandas>=1.3.0
- plotly>=5.0.0
- numpy>=1.20.0
- openpyxl>=3.0.0

## Usage

```bash
streamlit run furnace_app.py
```

The app will open in your default web browser at `http://localhost:8501`.

## Features

### Customizable Parameters

**Material & Process:**
- Metal mass (kg)
- Reaction temperature (K)
- Batch time (hours)

**Geometry:**
- Furnace radius and height
- Square cylinder or custom dimensions
- Automatic volume calculations

**Material Properties:**
- Thermal conductivity for refractory, copper, graphite, and insulation
- Layer thicknesses
- Emissivity values

**Heating Method Specifics:**
- Laser: generation efficiency, absorption efficiency
- Resistive-Radiative: heater temperature offset, emissivity
- Electric Arc: voltage, electrode loss fraction
- Induction: coupling efficiency, decay length
- Plasma: gas flow rates, torch power

### Outputs

- **Efficiency Comparison Table** - Side-by-side comparison of all methods
- **Interactive Charts** - Bar charts showing efficiency and power requirements
- **Detailed Breakdowns** - Heat loss components for each method
- **Recommendations** - Best heating method based on overall efficiency

## Physics

The calculator implements fundamental heat transfer equations:

**Conduction (Fourier's Law):**
```
Q = k × A × ΔT / thickness
```

**Radiation (Stefan-Boltzmann Law):**
```
Q = ε × σ × (T⁴ - T₀⁴) × A
σ = 5.67 × 10⁻⁸ W/m²·K⁴
```

**Thermal Resistance (Cylindrical):**
```
R = ln(r_outer/r_inner) / (2πLk)
```

## Based On

This application is based on the Excel calculator "Furnace Heat Loss for FeS.xlsx" and provides an interactive interface for exploring different furnace designs and operating conditions.

## License

MIT License
