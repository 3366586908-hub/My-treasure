import streamlit as st
import pandas as pd
import plotly.express as px

# --- 1. Load and Process Data ---
@st.cache_data 
def load_data():
    # Assuming 'sensor_data.csv' is in the same directory as this script
    df = pd.read_csv('sensor_data.csv')
    df['Timestamp'] = pd.to_datetime(df['Timestamp'])
    
    # CRITICAL FIX: Sort by time, otherwise the line chart will look like a spiderweb!
    df = df.sort_values(by='Timestamp')
    return df

df = load_data()

# --- 2. Page Configuration (Requirement 2) ---
st.set_page_config(page_title="Temperature Sensor Dashboard", page_icon="🌡️", layout="wide")
st.title("🌡️ Temperature Sensor Data Dashboard")

# --- 3. Data Description Paragraph (Requirement 4) ---
st.markdown("""
**About this Dashboard:**
This dashboard visualizes temperature data collected from various environmental sensors. 
The dataset contains three core fields: `Timestamp` (when the data was collected), 
`Sensor_ID` (the specific device), and `Temperature` (in degrees Celsius). 
You can use the sidebar to filter for specific sensors. Below, you will find key summary 
metrics, a time-series line chart showing temperature trends over time, and a box plot 
comparing the distribution and outliers across different sensors.
""")
st.divider()

# --- 4. Sidebar and Interactivity ---
st.sidebar.header("Filter Options")
selected_sensors = st.sidebar.multiselect(
    "Select Sensor ID(s):",
    options=df['Sensor_ID'].unique(),
    default=df['Sensor_ID'].unique()
)
filtered_df = df[df['Sensor_ID'].isin(selected_sensors)]

# Summary Metrics (KPI Cards)
col1, col2, col3 = st.columns(3)
avg_temp = filtered_df['Temperature'].mean()
max_temp = filtered_df['Temperature'].max()
min_temp = filtered_df['Temperature'].min()

col1.metric("Average Temperature", f"{avg_temp:.1f} °C" if pd.notnull(avg_temp) else "N/A")
col2.metric("Maximum Temperature", f"{max_temp:.1f} °C" if pd.notnull(max_temp) else "N/A")
col3.metric("Minimum Temperature", f"{min_temp:.1f} °C" if pd.notnull(min_temp) else "N/A")

# --- 5. Data Visualizations (Requirement 3) ---
st.subheader("Data Visualizations")

# Chart 1: Line Chart (Time Series)
st.markdown("**Temperature Trends Over Time**")
fig_line = px.line(
    filtered_df, 
    x='Timestamp', 
    y='Temperature', 
    color='Sensor_ID',
    title="Temperature Readings Over Time",
    labels={'Temperature': 'Temperature (°C)', 'Timestamp': 'Date & Time'}
)
# Optional: Uncomment the line below to limit the Y-axis if extreme outliers distort the view
# fig_line.update_yaxes(range=[10, 35]) 
st.plotly_chart(fig_line, use_container_width=True)

# Chart 2: Box Plot (Distribution & Outliers)
st.markdown("**Temperature Distribution by Sensor**")
fig_box = px.box(
    filtered_df, 
    x='Sensor_ID', 
    y='Temperature', 
    color='Sensor_ID',
    title="Temperature Distribution and Outliers by Sensor",
    points="all" # Show all data points on the box plot
)
st.plotly_chart(fig_box, use_container_width=True)

# Raw Data Viewer
with st.expander("View Raw Data"):
    st.dataframe(filtered_df, use_container_width=True)
