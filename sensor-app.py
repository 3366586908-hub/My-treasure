import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from datetime import datetime, timedelta
import os

# --- STEP 1: DUMMY DATA GENERATION (Run once to create the file) ---
# If you already have 'sensor_data.csv' in your folder, you can ignore this block.
if not os.path.exists('sensor_data.csv'):
    dates = [datetime(2023, 10, 1) + timedelta(hours=i) for i in range(150)]
    sensors = ['Sensor_A', 'Sensor_B', 'Sensor_C']
    data = []
    for d in dates:
        for s in sensors:
            temp = np.random.normal(loc=22, scale=3) # Base temp around 22C
            data.append([d, s, round(temp, 2)])
    pd.DataFrame(data, columns=['Timestamp', 'Sensor_ID', 'Temperature']).to_csv('sensor_data.csv', index=False)

# --- STEP 2: LOAD & PREP DATA ---
@st.cache_data # Caches data for better performance
def load_data():
    df = pd.read_csv('sensor_data.csv')
    # Convert Timestamp to datetime object
    df['Timestamp'] = pd.to_datetime(df['Timestamp'])
    return df

df = load_data()

# --- STEP 3: DASHBOARD LAYOUT & STRUCTURE ---
# Configure page settings
st.set_page_config(page_title="Sensor Data Dashboard", page_icon="🌡️", layout="wide")

# Sidebar for filtering
st.sidebar.header("Filter Options")
selected_sensors = st.sidebar.multiselect(
    "Select Sensor ID(s):",
    options=df['Sensor_ID'].unique(),
    default=df['Sensor_ID'].unique()
)

# Filter the dataframe based on selection
filtered_df = df[df['Sensor_ID'].isin(selected_sensors)]
filtered_df = filtered_df.sort_values(by='Timestamp')

# Main Title
st.title("🌡️ Temperature Sensor Dashboard")

# --- STEP 4: PARAGRAPH DESCRIBING DATA ---
st.markdown("""
**About this Dashboard:**
This dashboard visualizes temperature data collected from various environmental sensors. 
The dataset contains a `Timestamp` (when the reading was taken), a `Sensor_ID` (the specific device), 
and the `Temperature` in degrees Celsius. Use the sidebar to filter by specific sensors. 
Below, you can view key summary metrics, a time-series line chart to observe temperature fluctuations over time, 
and a box plot to compare the distribution and variance of temperatures between different sensors.
""")
st.divider()

# Display Key Metrics
col1, col2, col3 = st.columns(3)
avg_temp = filtered_df['Temperature'].mean()
max_temp = filtered_df['Temperature'].max()
min_temp = filtered_df['Temperature'].min()

col1.metric("Average Temperature", f"{avg_temp:.1f} °C" if pd.notnull(avg_temp) else "N/A")
col2.metric("Maximum Temperature", f"{max_temp:.1f} °C" if pd.notnull(max_temp) else "N/A")
col3.metric("Minimum Temperature", f"{min_temp:.1f} °C" if pd.notnull(min_temp) else "N/A")

# --- STEP 5: VISUALIZATIONS ---
st.subheader("Data Visualizations")

# 1. Time Series Line Chart
st.markdown("**Temperature Trends Over Time**")
fig_line = px.line(
    filtered_df, 
    x='Timestamp', 
    y='Temperature', 
    color='Sensor_ID',
    title="Temperature Readings Over Time",
    labels={'Temperature': 'Temperature (°C)', 'Timestamp': 'Date & Time'}
)
st.plotly_chart(fig_line, use_container_width=True)

# 2. Distribution / Box Plot
st.markdown("**Temperature Distribution by Sensor**")
fig_box = px.box(
    filtered_df, 
    x='Sensor_ID', 
    y='Temperature', 
    color='Sensor_ID',
    title="Distribution of Temperatures per Sensor",
    points="all" # Shows all data points on the box plot
)
st.plotly_chart(fig_box, use_container_width=True)

# 3. Raw Data Expander (Good practice for analysts)
with st.expander("View Raw Data"):
    st.dataframe(filtered_df.sort_values(by='Timestamp', ascending=False), use_container_width=True)
