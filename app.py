import streamlit as st
import mysql.connector
import pandas as pd

# Page config
st.set_page_config(page_title="Smart Attendance System", layout="wide")

# MySQL Connection
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Vishal@123",
        database="attendance_system"
    )

# Fetch Data
def fetch_data():
    conn = get_connection()
    query = "SELECT * FROM attendance"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# Title
st.title("Smart Attendance Dashboard")

# Load Data
df = fetch_data()

# Convert date column
df['date'] = pd.to_datetime(df['date'])

# -------------------------
# Sidebar Filters
# -------------------------
st.sidebar.header("Filters")

# Date filter
selected_date = st.sidebar.date_input("Select Date")

# Person filter
names = df['name'].unique()
selected_name = st.sidebar.selectbox("Select Person", ["All"] + list(names))

# Apply filters
filtered_df = df.copy()

if selected_date:
    filtered_df = filtered_df[filtered_df['date'] == pd.to_datetime(selected_date)]

if selected_name != "All":
    filtered_df = filtered_df[filtered_df['name'] == selected_name]

# -------------------------
# Display Data
# -------------------------
st.subheader("Filtered Attendance Data")
st.dataframe(filtered_df)

# -------------------------
# Metrics
# -------------------------
st.subheader("Summary")

col1, col2 = st.columns(2)

col1.metric("Total Records", len(df))
col2.metric("Today's Attendance", len(df[df['date'] == pd.Timestamp.today().normalize()]))

# -------------------------
# Person-wise Count
# -------------------------
st.subheader("Person-wise Attendance Count")

count_df = df['name'].value_counts().reset_index()
count_df.columns = ['Name', 'Count']

st.bar_chart(count_df.set_index('Name'))

# -------------------------
# Daily Trend
# -------------------------
st.subheader("Daily Attendance Trend")

daily_df = df.groupby('date').size()
st.line_chart(daily_df)

# -------------------------
# Download Option
# -------------------------
st.subheader("Download Data")

csv = df.to_csv(index=False).encode('utf-8')

st.download_button(
    label="Download CSV",
    data=csv,
    file_name='attendance.csv',
    mime='text/csv',
)