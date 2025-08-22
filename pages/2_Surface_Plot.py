# ---- Import libraries ---- # 
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

# ---- Import variables & functions from other scripts ---- # 
from process_inputs import CF_GB_solar, CF_GB_wind, demand      
from functions import get_supply, simulate_storage

# ---- Import configuration parameters ---- #
import yaml
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

share_solar = config["share_solar"]
share_wind = config["share_wind"]
share_onshore = config["share_onshore"]
share_offshore = config["share_offshore"]

# ---- Streamlit app setup ---- #
st.set_page_config(page_title="Surface Plot", page_icon=":chart_with_downwards_trend:", layout="wide")
st.title("Surface Plot")
st.markdown("Generate combinations of renewable capacity, storage volume and electrolyser power which maintain a minimum level of energy in storage throughout the entire simulation period")

# ---- Let user set input parameters ---- #
st.divider()
st.subheader("Input parameters")

# SET storage parameters
col_renewables_capacity, col_max_storage_volume, col_electrolyser_power = st.columns(3)
with col_electrolyser_power:
    min_renewable_capacity, max_renewable_capacity = st.slider("Renewable capacity range", min_value=0, max_value=350, value=(250,350), step=1)
with col_max_storage_volume:
    min_max_storage_volume, max_max_storage_volume = st.slider("Storage volume range", min_value=0, max_value=350*100, value=(20*1000,150*1000), step=1000)
with col_renewables_capacity:
    min_electrolyser_power, max_electrolyser_power = st.slider("Electrolyser power range", min_value=0, max_value=300, value=(20,150), step=1)

# SET grid search granularity
col_num_renewable_capacity, col_num_max_storage_volume, col_num_electrolyser_power = st.columns(3)
with col_num_renewable_capacity:
    num_renewable_capacity = st.number_input("Number of renewable capacity points", min_value=1, max_value=500, value=20)
with col_num_max_storage_volume:
    num_max_storage_volume = st.number_input("Number of storage volume points", min_value=1, max_value=500, value=20)
with col_num_electrolyser_power:
    num_electrolyser_power = st.number_input("Number of electrolyser power points", min_value=1, max_value=500, value=20)

# get ranges for running the energy in storage simulation
renewable_capacity_range = np.linspace(min_renewable_capacity, max_renewable_capacity, num_renewable_capacity)
max_storage_volume_range = np.linspace(min_max_storage_volume, max_max_storage_volume, num_max_storage_volume)
electrolyser_power_range = np.linspace(min_electrolyser_power, max_electrolyser_power, num_electrolyser_power)

# SET efficiency parameters, initial storage level and contingency storage volume
col_e_in, col_e_out, col_initial_storage_level, col_contingency_storage_volume = st.columns(4)
with col_e_in:
    e_in = st.number_input("Electrolyser Efficiency (Charge)", min_value=0.0, max_value=1.0, value=0.74, step=0.01) # electrolysis
with col_e_out:
    e_out = st.number_input("Electrolyser Efficiency (Discharge)", min_value=0.0, max_value=1.0, value=0.55, step=0.01) # electricity generation from hydrogen
with col_initial_storage_level:
    initial_storage_level = st.slider("Initial Storage Level (GWh)", min_value=0, max_value=200*1000, value=50*1000, step=1)
with col_contingency_storage_volume:
    contingency_storage_volume = st.slider("Contingency Storage Volume (GWh)", min_value=0, max_value=50*1000, value=10*1000, step=1000)


# ---- Construct the 3d surface ---- #

if st.button("Run Simulation"): # only run when button is clicked
    
    result_combos = []

    for renewable_capacity in renewable_capacity_range:

        supply = get_supply(renewable_capacity, share_solar, share_wind, share_offshore, share_onshore, CF_GB_solar['national'], CF_GB_wind['onshore'], CF_GB_wind['offshore'])

        last_power = None  # track previous electrolyser power

        for max_storage_volume in max_storage_volume_range:
        
            for electrolyser_power in electrolyser_power_range:
                combo = renewable_capacity, max_storage_volume, electrolyser_power
        
                # run simulation
                energy_in_storage = simulate_storage(demand, supply, electrolyser_power, max_storage_volume, initial_storage_level, e_in, e_out)
                energy_in_storage_final = simulate_storage(demand, supply, electrolyser_power, max_storage_volume, energy_in_storage[-1], e_in, e_out)
                
                if np.all(energy_in_storage_final > contingency_storage_volume):
                    
                    if last_power is None or electrolyser_power < last_power: # Only save if it's the first or if electrolyser_power < last one
                        result_combos.append(combo)
                        last_power = electrolyser_power
                    break  # stop checking more electrolyser powers for this storage
    
    # ---- Process results ---- #
    result_combos_df = pd.DataFrame(result_combos, columns=["renewable_capacity", "max_storage_volume", "electrolyser_power"])

    # for triplets with same max_storage_volume and electrolyser_power keep only lowest renewable_capacity
    result_combos_df_filtered = (
        result_combos_df.loc[
            result_combos_df.groupby(
                ["max_storage_volume", "electrolyser_power"]
            )["renewable_capacity"].idxmin()
        ]
        .reset_index(drop=True))

    # Store results in session state (to keep surface plot even when moving to a different page)
    st.session_state['result_combos_df_filtered'] = result_combos_df_filtered

if 'result_combos_df_filtered' in st.session_state:
    result_combos_df_filtered = st.session_state['result_combos_df_filtered']

    # ---- Plot the surface ---- #
    renewable_capacity_vals = result_combos_df_filtered["renewable_capacity"]
    storage_volume_vals = result_combos_df_filtered["max_storage_volume"]
    electrolyser_power_vals = result_combos_df_filtered["electrolyser_power"]

    surface_plot_figure = plt.figure(figsize=(25, 15),dpi=200)
    ax = surface_plot_figure.add_subplot(111, projection='3d')

    # surface interpolation between points
    surf = ax.plot_trisurf(
        electrolyser_power_vals, 
        renewable_capacity_vals, 
        storage_volume_vals, 
        cmap='viridis',
        linewidth=5,
        antialiased=True,
        alpha=0.8)  # transparent so dots are still visible

    # scatter (optional, to still show the points)
    ax.scatter(electrolyser_power_vals, renewable_capacity_vals, storage_volume_vals,
                color='black', s=10)

    ax.set_xlabel("Electrolyser Power (GW)", color="white", labelpad=20)
    ax.set_ylabel("Renewable Capacity (GW)", color="white", labelpad=20)
    ax.set_zlabel("Storage Volume (GWh)", color="white", labelpad=10)

    # Rotate Z-axis label
    ax.zaxis.label.set_rotation(180)

    # Colorbar linked to surface
    cbar = surface_plot_figure.colorbar(surf, orientation='vertical', shrink=0.4, aspect=5, pad=0.01)
    cbar.ax.tick_params(labelsize=10, color="white", labelcolor="white")

    # Set background colors for dark theme
    surface_plot_figure.patch.set_facecolor('#0e1117')  # Figure background
    ax.set_facecolor('#0e1117')                              # Plot area background

    # Set tick and spine colors to white for visibility
    ax.tick_params(colors='white')
    for spine in ax.spines.values():
        spine.set_color('white')

    # Set grid and view angle
    ax.grid(True, color='white', linestyle='--', linewidth=0.5)
    ax.set_facecolor('#0e1117')  # Set plot area background color
    ax.view_init(elev=5, azim=50)

    st.pyplot(surface_plot_figure)
