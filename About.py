# ---- Import libraries ---- # 
import streamlit as st


st.set_page_config(page_title="About", page_icon=":white_square_button:", layout="wide")
# st.title("About the project")
st.markdown(
    "## About the project \n " 
    "The purpose of this script is to simulate the amount of energy in storage (e.g., in a large-scale $H_2$ cavern) based on user-defined storage properties  \n"
    "## Inputs  \n "
    "- **Demand**. Hourly UK demand data. For the test version displayed here, hourly figures from a random month were taken and scaled to approximately match future levels \n"
    "- **Supply**. 100\% renewable supply based on capacity factors from RenewablesNinja, with an assumed 80:20 split between wind and solar and 70:30 between offshore and onshore wind \n"
    "## Further improvements needed  \n"
    "- Enable users to upload their own demand and supply data (this is a beta version with essentially test data) \n"
    "- Enable users to manipulate and visualize supply and demand data \n"
    "## Acknowledgement(s) \n"
    "- This work is based on an MSci project thesis submitted to University College London in March 2024 \n"
)