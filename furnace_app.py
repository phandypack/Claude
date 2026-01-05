import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np

st.set_page_config(page_title="Furnace Heat Loss Calculator for FeS", layout="wide")

st.title("Furnace Heat Loss Calculator for FeS Production")
st.markdown("Calculate heat losses and furnace efficiency for different heating methods")

# Sidebar for inputs
st.sidebar.header("Input Parameters")

# Material properties
st.sidebar.subheader("Material & Process")
metal_mass = st.sidebar.slider("Metal mass (kg)", min_value=0.1, max_value=10000.0, value=100.0, step=0.1, key="metal_mass_slider")
ore_density = 4.75  # kg/L
fes_ratio = 1.57
ore_required = metal_mass * 2.148
fes_required = metal_mass * fes_ratio

# Temperature inputs
st.sidebar.subheader("Temperature Settings")
min_reaction_temp = 1773.0  # K
actual_reaction_temp = st.sidebar.slider("Actual reaction temperature (K)", min_value=1773, max_value=3000, value=1973, step=10, key="reaction_temp_slider")
surrounding_temp = st.sidebar.slider("Surrounding temperature (K)", min_value=273, max_value=1000, value=473, step=10, key="surr_temp_slider")

# Time parameters
st.sidebar.subheader("Process Timing")
batch_time = st.sidebar.slider("Batch time (hours)", min_value=0.1, max_value=48.0, value=4.0, step=0.1, key="batch_time_slider")
batch_time_sec = batch_time * 3600

# Geometry controls
st.sidebar.subheader("Reactor Geometry")
fill_fraction = 1.0
min_melt_volume = fes_required * 1000 / ore_density / fill_fraction  # cm³
min_melt_volume_m3 = min_melt_volume / 1000000

# Default geometry (square cylinder: height = 2*radius)
default_radius = (min_melt_volume_m3 / (2 * np.pi)) ** (1/3)
default_height = 2 * default_radius

geometry_type = st.sidebar.radio("Geometry Type", ["Square Cylinder (H=2R)", "Custom"])

if geometry_type == "Square Cylinder (H=2R)":
    radius = default_radius
    height = 2 * radius
    st.sidebar.info(f"Radius: {radius*100:.2f} cm\nHeight: {height*100:.2f} cm")
else:
    # Dynamic max values based on metal mass (allow up to 50x the default geometry for very large masses)
    max_radius_cm = max(20.0, default_radius * 100 * 50)

    # Dynamic step size - use larger steps for bigger geometries
    radius_step = 0.1 if max_radius_cm < 100 else 1.0 if max_radius_cm < 1000 else 10.0

    radius = st.sidebar.slider("Melt holder radius (cm)",
                               min_value=0.5,
                               max_value=max_radius_cm,
                               value=min(default_radius*100, max_radius_cm),
                               step=radius_step) / 100  # Convert to meters

    # Height is automatically calculated based on radius and required volume
    # Volume = π × r² × h  →  h = Volume / (π × r²)
    height = min_melt_volume_m3 / (np.pi * radius**2)

    st.sidebar.info(f"Height (auto-calculated): {height*100:.2f} cm")

surface_area = np.pi * radius**2  # m²
side_wall_area = 2 * np.pi * radius * height  # m²

# Material properties for calculations
min_energy_reaction = 3.2  # GJ/tonne
min_energy_input = min_energy_reaction * (metal_mass / 1000)  # GJ
min_power = (min_energy_input * 1000000) / batch_time_sec  # kW (convert GJ to kJ)

# Display key calculations
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("FeS Required", f"{fes_required:.3f} kg")
    st.metric("Melt Volume", f"{min_melt_volume:.2f} cm³")
with col2:
    st.metric("Radius", f"{radius*100:.2f} cm")
    st.metric("Height", f"{height*100:.2f} cm")
with col3:
    st.metric("Surface Area", f"{surface_area*10000:.2f} cm²")
    st.metric("Min Power Required", f"{min_power:.3f} kW")

st.markdown("---")

# Constants
STEFAN_BOLTZMANN = 5.67e-8  # W/m²K⁴

# Heat Loss Calculations for Each Heat Source
st.header("Heat Loss Analysis by Heat Source")

# Material properties
refractory_k = 1.5  # W/mK
copper_k = 400  # W/mK
graphite_k = 100  # W/mK
insulation_k = 0.2  # W/mK

# Thicknesses (m)
refractory_thickness = 0.05
copper_thickness = 0.01
graphite_thickness = 0.02
insulation_thickness = 0.1

results = []

# 1. LASER
st.subheader("1. Laser Furnace")
with st.expander("Laser - Heat Loss Details"):
    # Radiative loss from melt surface
    melt_emissivity = 0.8
    q_rad_loss = melt_emissivity * STEFAN_BOLTZMANN * (actual_reaction_temp**4 - surrounding_temp**4)  # W/m²
    Q_rad_loss = q_rad_loss * surface_area / 1000  # kW

    # Conductive loss through walls
    r1 = radius
    thermal_resistance_refrac = np.log((r1 + refractory_thickness) / r1) / (2 * np.pi * height * refractory_k)
    thermal_resistance_copper = np.log((r1 + refractory_thickness + copper_thickness) / (r1 + refractory_thickness)) / (2 * np.pi * height * copper_k)
    total_resistance = thermal_resistance_refrac + thermal_resistance_copper
    Q_conductive = (actual_reaction_temp - surrounding_temp) / total_resistance / 1000  # kW

    total_losses_laser = Q_rad_loss + Q_conductive
    laser_power_required = min_power + total_losses_laser
    furnace_eff_laser = (laser_power_required - total_losses_laser) / laser_power_required

    generation_eff_laser = 0.80
    absorption_eff_laser = 0.89
    overall_eff_laser = generation_eff_laser * absorption_eff_laser * furnace_eff_laser

    st.write(f"**Radiative Loss:** {Q_rad_loss:.4f} kW")
    st.write(f"**Conductive Loss:** {Q_conductive:.4f} kW")
    st.write(f"**Total Losses:** {total_losses_laser:.4f} kW")
    st.write(f"**Furnace Efficiency:** {furnace_eff_laser*100:.2f}%")
    st.write(f"**Overall Efficiency:** {overall_eff_laser*100:.2f}%")

results.append({
    'Heat Source': 'Laser',
    'Generation Eff (%)': generation_eff_laser * 100,
    'Absorption Eff (%)': absorption_eff_laser * 100,
    'Furnace Eff (%)': furnace_eff_laser * 100,
    'Overall Eff (%)': overall_eff_laser * 100,
    'Total Losses (kW)': total_losses_laser,
    'Power Required (kW)': laser_power_required
})

# 2. RESISTIVE-RADIATIVE
st.subheader("2. Resistive-Radiative Furnace")
with st.expander("Resistive-Radiative - Heat Loss Details"):
    # Radiative heat transfer between heater and material
    heater_temp = actual_reaction_temp + 200  # K
    heater_radius = radius + 0.02  # 2cm gap
    material_emissivity = 0.8
    heater_emissivity = 0.9

    # Simplified radiative calculation
    A_material = 2 * np.pi * radius * height + 2 * np.pi * radius**2
    q_rad_in = material_emissivity * heater_emissivity * STEFAN_BOLTZMANN * (heater_temp**4 - actual_reaction_temp**4)
    Q_rad_in = q_rad_in * A_material / 1000  # kW

    # Heat loss through walls
    thermal_resistance_refrac_rr = np.log((radius + refractory_thickness) / radius) / (2 * np.pi * height * refractory_k)
    Q_loss_walls = (actual_reaction_temp - surrounding_temp) / thermal_resistance_refrac_rr / 1000

    total_losses_rr = Q_loss_walls
    rr_power_required = min_power + total_losses_rr
    furnace_eff_rr = (rr_power_required - total_losses_rr) / rr_power_required

    generation_eff_rr = 0.99
    absorption_eff_rr = 0.99
    overall_eff_rr = generation_eff_rr * absorption_eff_rr * furnace_eff_rr

    st.write(f"**Heater Temperature:** {heater_temp:.0f} K")
    st.write(f"**Heat Loss through Walls:** {Q_loss_walls:.4f} kW")
    st.write(f"**Total Losses:** {total_losses_rr:.4f} kW")
    st.write(f"**Furnace Efficiency:** {furnace_eff_rr*100:.2f}%")
    st.write(f"**Overall Efficiency:** {overall_eff_rr*100:.2f}%")

results.append({
    'Heat Source': 'Resistive-Radiative',
    'Generation Eff (%)': generation_eff_rr * 100,
    'Absorption Eff (%)': absorption_eff_rr * 100,
    'Furnace Eff (%)': furnace_eff_rr * 100,
    'Overall Eff (%)': overall_eff_rr * 100,
    'Total Losses (kW)': total_losses_rr,
    'Power Required (kW)': rr_power_required
})

# 3. ELECTRIC ARC
st.subheader("3. Electric Arc Furnace (DC)")
with st.expander("Electric Arc - Heat Loss Details"):
    # Simplified electric arc model
    # Arc efficiency is typically high
    arc_voltage = 150  # V
    electrode_resistance_loss_fraction = 0.05

    total_losses_arc = min_power * 0.08  # ~8% losses typical for electric arc
    arc_power_required = min_power + total_losses_arc
    furnace_eff_arc = (arc_power_required - total_losses_arc) / arc_power_required

    generation_eff_arc = 0.94
    absorption_eff_arc = 0.99
    overall_eff_arc = generation_eff_arc * absorption_eff_arc * furnace_eff_arc

    st.write(f"**Arc Voltage:** {arc_voltage} V")
    st.write(f"**Total Losses:** {total_losses_arc:.4f} kW")
    st.write(f"**Furnace Efficiency:** {furnace_eff_arc*100:.2f}%")
    st.write(f"**Overall Efficiency:** {overall_eff_arc*100:.2f}%")

results.append({
    'Heat Source': 'Electric Arc',
    'Generation Eff (%)': generation_eff_arc * 100,
    'Absorption Eff (%)': absorption_eff_arc * 100,
    'Furnace Eff (%)': furnace_eff_arc * 100,
    'Overall Eff (%)': overall_eff_arc * 100,
    'Total Losses (kW)': total_losses_arc,
    'Power Required (kW)': arc_power_required
})

# 4. INDUCTION
st.subheader("4. Induction Furnace")
with st.expander("Induction - Heat Loss Details"):
    # Conductive loss through walls
    thermal_resistance_refrac_ind = np.log((radius + refractory_thickness) / radius) / (2 * np.pi * height * refractory_k)
    thermal_resistance_copper_ind = np.log((radius + refractory_thickness + copper_thickness) / (radius + refractory_thickness)) / (2 * np.pi * height * copper_k)
    total_resistance_ind = thermal_resistance_refrac_ind + thermal_resistance_copper_ind
    Q_loss_walls_ind = (actual_reaction_temp - surrounding_temp) / total_resistance_ind / 1000

    # Bottom loss
    thermal_resistance_bottom = refractory_thickness / (refractory_k * surface_area) + copper_thickness / (copper_k * surface_area)
    Q_loss_bottom = (actual_reaction_temp - surrounding_temp) / thermal_resistance_bottom / 1000

    # Radiative loss
    Q_rad_loss_ind = melt_emissivity * STEFAN_BOLTZMANN * (actual_reaction_temp**4 - surrounding_temp**4) * surface_area / 1000

    total_losses_ind = Q_loss_walls_ind + Q_loss_bottom + Q_rad_loss_ind
    ind_power_required = min_power + total_losses_ind
    furnace_eff_ind = (ind_power_required - total_losses_ind) / ind_power_required

    # Induction coupling efficiency
    max_coupling_eff = 0.93
    radial_gap = refractory_thickness
    decay_length = 0.1
    n = 1.5
    coupling_eff_ind = max_coupling_eff * (1 + (radial_gap / decay_length)) ** (-n)

    generation_eff_ind = 0.90
    overall_eff_ind = generation_eff_ind * coupling_eff_ind * furnace_eff_ind

    st.write(f"**Wall Losses:** {Q_loss_walls_ind:.4f} kW")
    st.write(f"**Bottom Losses:** {Q_loss_bottom:.4f} kW")
    st.write(f"**Radiative Losses:** {Q_rad_loss_ind:.4f} kW")
    st.write(f"**Total Losses:** {total_losses_ind:.4f} kW")
    st.write(f"**Coupling Efficiency:** {coupling_eff_ind*100:.2f}%")
    st.write(f"**Furnace Efficiency:** {furnace_eff_ind*100:.2f}%")
    st.write(f"**Overall Efficiency:** {overall_eff_ind*100:.2f}%")

results.append({
    'Heat Source': 'Induction',
    'Generation Eff (%)': generation_eff_ind * 100,
    'Absorption Eff (%)': coupling_eff_ind * 100,
    'Furnace Eff (%)': furnace_eff_ind * 100,
    'Overall Eff (%)': overall_eff_ind * 100,
    'Total Losses (kW)': total_losses_ind,
    'Power Required (kW)': ind_power_required
})

# 5. PLASMA
st.subheader("5. Plasma Furnace")
with st.expander("Plasma - Heat Loss Details"):
    # Plasma parameters
    hot_plasma_temp = 10000  # K
    gas_heat_capacity = 5200  # J/kgK (effective)
    torch_power = 50  # kW per torch

    # Gas flow and heat transfer
    # Estimate gas cooling from hot plasma to melt temperature
    gas_mass_flow_per_mw = 0.05  # kg/s per MW
    total_power_mw = min_power / 1000
    gas_flow = gas_mass_flow_per_mw * total_power_mw

    # Heat lost in exiting gas
    exit_temp = actual_reaction_temp + 500  # Gas exits hotter than melt
    Q_gas_loss = gas_flow * gas_heat_capacity * (exit_temp - surrounding_temp) / 1000  # kW

    # Wall losses
    Q_wall_loss_plasma = (actual_reaction_temp - surrounding_temp) / thermal_resistance_refrac_rr / 1000

    total_losses_plasma = Q_gas_loss + Q_wall_loss_plasma
    plasma_power_required = min_power + total_losses_plasma
    furnace_eff_plasma = (plasma_power_required - total_losses_plasma) / plasma_power_required

    generation_eff_plasma = 0.70
    absorption_eff_plasma = furnace_eff_plasma  # Absorption included in furnace efficiency
    overall_eff_plasma = generation_eff_plasma * furnace_eff_plasma

    num_torches = np.ceil(plasma_power_required / torch_power)

    st.write(f"**Hot Plasma Temperature:** {hot_plasma_temp} K")
    st.write(f"**Gas Flow Rate:** {gas_flow:.4f} kg/s")
    st.write(f"**Gas Exit Loss:** {Q_gas_loss:.4f} kW")
    st.write(f"**Wall Loss:** {Q_wall_loss_plasma:.4f} kW")
    st.write(f"**Total Losses:** {total_losses_plasma:.4f} kW")
    st.write(f"**Number of Torches Needed:** {int(num_torches)}")
    st.write(f"**Furnace Efficiency:** {furnace_eff_plasma*100:.2f}%")
    st.write(f"**Overall Efficiency:** {overall_eff_plasma*100:.2f}%")

results.append({
    'Heat Source': 'Plasma',
    'Generation Eff (%)': generation_eff_plasma * 100,
    'Absorption Eff (%)': absorption_eff_plasma * 100,
    'Furnace Eff (%)': furnace_eff_plasma * 100,
    'Overall Eff (%)': overall_eff_plasma * 100,
    'Total Losses (kW)': total_losses_plasma,
    'Power Required (kW)': plasma_power_required
})

# Results Summary
st.markdown("---")
st.header("Efficiency Comparison")

df_results = pd.DataFrame(results)

# Display table
st.dataframe(df_results.style.format({
    'Generation Eff (%)': '{:.2f}',
    'Absorption Eff (%)': '{:.2f}',
    'Furnace Eff (%)': '{:.2f}',
    'Overall Eff (%)': '{:.2f}',
    'Total Losses (kW)': '{:.4f}',
    'Power Required (kW)': '{:.4f}'
}))

# Visualization
col1, col2 = st.columns(2)

with col1:
    # Overall efficiency comparison
    fig_eff = px.bar(df_results,
                     x='Heat Source',
                     y='Overall Eff (%)',
                     title='Overall Efficiency by Heat Source',
                     color='Overall Eff (%)',
                     color_continuous_scale='RdYlGn')
    fig_eff.update_layout(showlegend=False)
    st.plotly_chart(fig_eff)

with col2:
    # Efficiency breakdown
    fig_breakdown = go.Figure()
    fig_breakdown.add_trace(go.Bar(name='Generation', x=df_results['Heat Source'], y=df_results['Generation Eff (%)']))
    fig_breakdown.add_trace(go.Bar(name='Absorption', x=df_results['Heat Source'], y=df_results['Absorption Eff (%)']))
    fig_breakdown.add_trace(go.Bar(name='Furnace', x=df_results['Heat Source'], y=df_results['Furnace Eff (%)']))
    fig_breakdown.update_layout(title='Efficiency Components', barmode='group', yaxis_title='Efficiency (%)')
    st.plotly_chart(fig_breakdown)

# Power comparison
fig_power = px.bar(df_results,
                   x='Heat Source',
                   y=['Power Required (kW)', 'Total Losses (kW)'],
                   title='Power Requirements and Losses',
                   barmode='group')
st.plotly_chart(fig_power)

# Best option highlight
best_option = df_results.loc[df_results['Overall Eff (%)'].idxmax()]
st.success(f"**Recommended Heat Source:** {best_option['Heat Source']} with {best_option['Overall Eff (%)']:.2f}% overall efficiency")

# Footer
st.markdown("---")
st.caption("Furnace Heat Loss Calculator for FeS Production | Based on Excel Calculator")
