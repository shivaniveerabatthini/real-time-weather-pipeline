import streamlit as st
import mysql.connector
import pandas as pd
import time

# -------------------------
# Streamlit Dashboard Setup
# -------------------------
st.set_page_config(page_title="🌤️ Real-Time Weather Dashboard", layout="wide")
st.title("🌤️ Real-Time Weather Dashboard")
st.write("This dashboard shows the latest weather data collected from your pipeline.")

# -------------------------
# Database Configuration
# -------------------------
DB_CONFIG = {
    'host': 'hostt',        # Replace with your host
    'user': 'user_name',             # Replace with your MySQL username
    'password': 'password',         # Replace with your MySQL password
    'database': 'database_db'    # Replace with your database name
}

# Auto-refresh interval in seconds
REFRESH_INTERVAL = 10

# -------------------------
# Helper function: Fetch Data
# -------------------------
def fetch_weather_data():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        query = "SELECT * FROM weather ORDER BY recorded_at DESC"
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error connecting to database: {e}")
        return pd.DataFrame()

# -------------------------
# Main Dashboard Loop
# -------------------------
while True:
    # Fetch data
    df = fetch_weather_data()
    
    if df.empty:
        st.warning("No data found in the database.")
    else:
        # Convert recorded_at to datetime if it's not
        df['recorded_at'] = pd.to_datetime(df['recorded_at'])

        # Sidebar filter by city
        cities = df['city'].unique().tolist()
        selected_city = st.sidebar.selectbox("Select City", ["All"] + cities)
        
        if selected_city != "All":
            df = df[df['city'] == selected_city]
        
        # Display latest data
        st.subheader("Latest Weather Records")
        st.dataframe(df[['city', 'temperature', 'humidity', 'pressure', 'wind_speed', 'recorded_at']])

        # Charts
        st.subheader("Weather Trends Over Time")
        st.line_chart(df[['temperature', 'humidity', 'wind_speed']])

    # Wait and refresh
    time.sleep(REFRESH_INTERVAL)
    st.experimental_rerun()
