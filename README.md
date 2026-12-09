# ee335_load_estimation_project
# Project Overview
This repository includes scripts and data used for my EE 335 Honors Project. Completed in Fall '26.

The goal of this project is to create a predictive load forecast for aggregate active power load distributed by Allegheny Power Systems (APS) distribution zone, within the PJM Interconnection. APS covers Northern WV, and parts of PA, VA, and MD.

A complete writeup of the performance, motivations, and methodology behind the project can be found here: https://docs.google.com/document/d/1maqNybOXQNz7uhfEMkLV0IMiFycmDq0BU4ejsKtjw0o/edit?tab=t.0

# Components
data directory - stores data used for training the LightBGM model. Weather data from open-mateo --> meteo folder. Load data from EIA API --> EIA folder. Files outsid

load_forecasting directory --> contains app.py (GUI) and forecast.py (7-day prediction).

models - split_model.pkl --> trained on 80% of training dataset, used to estimate performance by testing on last 20%. full_model.pkl --> trained of 100% of training dataset, used within GUI. Files outside of GUI are combined datasets used for training and testing.

src - contains files for aquiring and processing data from EIA and open-mateo API, combining data into one dataset for training, and training split and full models with LightGBM

# Instructions for Running GUI
Make sure you have required dependencies installed on your system/venv, then run:

streamlit run PATH_TO_YOUR_DIRECTORY/load_forecasting/app.py

in your terminal.
