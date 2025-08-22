# ---- Import libraries ---- # 
import pandas as pd
import numpy as np

# ---- Define file import paths ---- #

# GB demand, net demand, units: MW
demand_import = pd.read_csv('inputs/demanddataupdate.csv')

# GB supply, wind CF
CF_GB_wind = pd.read_excel(
    io='inputs/ninja_wind_country_GB_current-merra-2_corrected.xlsx',
    sheet_name='ninja_wind_country_GB_current-m',usecols=[0,1,2,3],skiprows=[0,1])

# GB supply, solar CF
CF_GB_solar = pd.read_excel(
    io='inputs/ninja_pv_country_GB_merra-2_corrected.xlsx',
    sheet_name='ninja_pv_country_GB_merra-2_cor',usecols=[0, 1],skiprows=[0, 1])

# ---- Process demand ---- #

# demand scaling factor (scale demand and convert to GWh)
demand_scaling_factor = 1.61/1000
# mean demand by settlement period
demand_average = demand_import.groupby('SETTLEMENT_PERIOD')['ND'].mean().values

# sum 48 (30min) into 24 (hourly) intervals  
demand_average = demand_average.reshape(-1,2).sum(axis=1)

# tile demand_average to match length of the capacity factor dataset, change units to GW
df_demand = pd.DataFrame(np.tile(demand_average/1000, int(len(CF_GB_solar)/24)),columns=['Demand']) 

demand = np.tile(demand_average*demand_scaling_factor, int(len(CF_GB_solar)/24))
