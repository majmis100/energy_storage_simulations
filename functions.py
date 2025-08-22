import pandas as pd
import numpy as np
from numba import njit

# ---- Calculate renewable supply ---- #

# units: GWh

def get_supply(renewables_capacity, share_solar,share_wind, share_offshore, share_onshore, CF_solar, CF_onshore,CF_offshore):
    """
    Supply of renewables based on installed capacity, capacity mix, and CFs
    """
    
    supply = renewables_capacity * (share_solar*CF_solar + share_wind*(share_onshore*CF_onshore+share_offshore*CF_offshore))
    
    return np.array(supply)


# ---- Simulate energy in storage ---- # 

@njit(cache=True)

def simulate_storage(demand, supply, electrolyser_power, max_storage_volume,
                          initial_storage_level, e_in, e_out):
    """
    Simulates the level of energy in storage for N timesteps
    -------
    Inputs:
    - demand, supply; arrays with N timesteps
    - ...
    -------
    Returns:
    - Storage full or empty; Bool
    - Energy in storage at each of the timesteps; array
    """
    
    N = demand.size
    net = supply - demand
    s = np.empty(N, dtype=np.float64)

    prev = initial_storage_level
    for i in range(N):
        # deficit
        if net[i] < 0.0:
            need = -net[i]                       # energy demanded this step (same units as net)
            can_deliver = prev * e_out           # what storage can deliver this step
            if need >= can_deliver:              # storage empties
                curr = 0.0
            else:                                 # storage not emptied
                curr = prev - need / e_out
        else:
            # surplus (charge), limited by electrolyser power and tank capacity
            charge_power = net[i] if net[i] <= electrolyser_power else electrolyser_power
            curr = prev + charge_power * e_in
            if curr > max_storage_volume:
                curr = max_storage_volume

        s[i] = curr

        prev = curr

    return s
