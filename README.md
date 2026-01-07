# Furnace Heat Transfer Tools

A collection of tools for analyzing and understanding industrial furnace heat transfer and efficiency for FeS (Iron Sulfide) production.

## Projects

### 🔥 [furnace-app](./furnace-app)
Interactive Streamlit calculator for analyzing furnace heat loss and efficiency across different heating methods.

**Features:**
- Calculate heat losses for 5 different heating methods:
  - Laser Furnace
  - Resistive-Radiative Furnace
  - Electric Arc Furnace
  - Induction Furnace
  - Plasma Furnace
- Customize furnace geometry and material properties
- Compare overall efficiency across methods
- Real-time visualizations with Plotly

**Usage:**
```bash
cd furnace-app
pip install -r requirements.txt
streamlit run furnace_app.py
```

### 📚 [furnace explainer](./furnace%20explainer)
Interactive educational article explaining the physics of furnace heat transfer, inspired by [Bartosz Ciechanowski's](https://ciechanow.ski/) interactive explanations.

**Features:**
- Visual explanations of conduction, radiation, and convection
- Interactive sliders and real-time calculations
- Explore how geometry and materials affect heat loss
- No installation required - just open the HTML file in a browser

**Usage:**
```bash
open "furnace explainer/furnace_interactive.html"
```

## Background

This repository contains tools developed for analyzing industrial furnace design for FeS production. The projects provide both quantitative analysis (Streamlit calculator) and qualitative understanding (interactive explainer) of the heat transfer principles involved.

## Data Files

- `Furnace Heat Loss for FeS.xlsx` - Original Excel-based furnace calculator
- `Indsutrial Heat Figures.pptx` - Supporting presentation materials

## License

MIT License - Free to use for educational and research purposes
