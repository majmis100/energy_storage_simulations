# ---- Import libraries ---- # 
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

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
st.set_page_config(page_title="Energy Storage Level Simulation", page_icon=":battery:", layout="wide")
st.title("Energy Storage Level Simulation")
st.markdown("The simulation outputs the level of energy in storage for a given period based on storage charging and discharging dynamics and user-defined parameters")

# ---- Let user set input parameters ---- #
st.divider()
st.subheader("Input parameters")

# SET length of simulation
days = st.slider("Days in Simulation", min_value=1, max_value=len(demand)//24, value=len(demand)//24, step=1)

# SET storage parameters
col_renewables_capacity, col_max_storage_volume, col_electrolyser_power = st.columns(3)
with col_electrolyser_power:
    electrolyser_power = st.slider("Electrolyser Power (GW)", min_value=10, max_value=250, value=60, step=1)
with col_max_storage_volume:
    max_storage_volume = st.slider("Maximum Storage Volume (GWh)", min_value=0, max_value=200*1000, value=80, step=1000)
with col_renewables_capacity:
    renewables_capacity = st.slider("Renewables Capacity (GW)", min_value=0, max_value=500, value=285, step=1)       

# SET electrolyser efficiency parameters
col_e_in, col_e_out, col_initial_storage_level = st.columns(3)
with col_e_in:
    e_in = st.number_input("Electrolyser Efficiency (Charge)", min_value=0.0, max_value=1.0, value=0.74, step=0.01) # electrolysis
with col_e_out:
    e_out = st.number_input("Electrolyser Efficiency (Discharge)", min_value=0.0, max_value=1.0, value=0.55, step=0.01) # electricity generation from hydrogen
with col_initial_storage_level:
    initial_storage_level = st.slider("Initial Storage Level (GWh)", min_value=0, max_value=200*1000, value=0, step=1)

# generate supply and demand
supply = supply = get_supply(renewables_capacity, share_solar,share_wind,share_offshore,share_onshore, CF_GB_solar['national'], CF_GB_wind['onshore'],CF_GB_wind['offshore'])[:int(24*days)]
demand = demand[:int(24*days)]

# ---- Run simulation ---- #
energy_in_storage = simulate_storage(demand, supply, electrolyser_power, max_storage_volume, initial_storage_level, e_in, e_out)

# set last value of previous simulation as initial storage level
energy_in_storage_final = simulate_storage(demand, supply, electrolyser_power, max_storage_volume, energy_in_storage[-1], e_in, e_out)  

# ---- Plot energy in storage simulation ---- #
energy_in_storage_figure, ax = plt.subplots(dpi=300, figsize=(9, 4))
ax.plot(range(len(demand)), energy_in_storage_final, color='green')
ax.axhline(max_storage_volume, linestyle = "--", color='red')
ax.set_xlim(0, len(demand))
ax.set_ylim(0, 1.1 * max_storage_volume)
ax.set_xlabel("Time (hours)", color='white')
ax.set_ylabel("Energy in storage (GWh)", color='white')

# Set background colors for dark theme
energy_in_storage_figure.patch.set_facecolor('#0e1117')  # Figure background
ax.set_facecolor('#0e1117')                              # Plot area background

# Set tick and spine colors to white for visibility
ax.tick_params(colors='white')
for spine in ax.spines.values():
    spine.set_color('white')
ax.grid(True)
st.pyplot(energy_in_storage_figure)
