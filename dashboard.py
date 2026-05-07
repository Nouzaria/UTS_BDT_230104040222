"""
Smart Energy Consumption Analytics
dashboard.py - Streamlit Dashboard
"""

import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.linear_model import LinearRegression
import numpy as np

# ─────────────────────────────────────────────
# ABSOLUTE PATH
# ─────────────────────────────────────────────
BASE_DIR             = os.path.abspath(os.path.dirname(__file__))
OUTPUT_ENERGY_TOTAL  = os.path.join(BASE_DIR, "output", "energy_total")
OUTPUT_ENERGY_TIME   = os.path.join(BASE_DIR, "output", "energy_time")
OUTPUT_ML_ENERGY     = os.path.join(BASE_DIR, "output", "ml_energy")

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Energy Analytics",
    page_icon="⚡",
    layout="wide"
)

# ─────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    df_total = pd.read_parquet(OUTPUT_ENERGY_TOTAL)
    df_time  = pd.read_parquet(OUTPUT_ENERGY_TIME)
    df_ml    = pd.read_parquet(OUTPUT_ML_ENERGY)
    return df_total, df_time, df_ml

df_total, df_time, df_ml = load_data()

# ─────────────────────────────────────────────
# SIDEBAR - FILTER
# ─────────────────────────────────────────────
st.sidebar.title("⚡ Smart Energy")
st.sidebar.markdown("---")

sectors = df_total["sector"].unique().tolist()
selected_sector = st.sidebar.selectbox(
    "🏭 Pilih Sektor",
    options=["Semua Sektor"] + sectors
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📌 Info")
st.sidebar.info("Dashboard ini menampilkan analitik konsumsi energi berbasis IoT sensor.")

# ─────────────────────────────────────────────
# FILTER DATA BERDASARKAN SEKTOR
# ─────────────────────────────────────────────
if selected_sector == "Semua Sektor":
    df_total_filtered = df_total
    df_time_filtered  = df_time
    df_ml_filtered    = df_ml
else:
    df_total_filtered = df_total[df_total["sector"] == selected_sector]
    df_time_filtered  = df_time[df_time["sector"] == selected_sector]
    df_ml_filtered    = df_ml[df_ml["sector"] == selected_sector]

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.title("⚡ Smart Energy Consumption Analytics")
st.markdown("**Studi Kasus:** Monitoring konsumsi energi kawasan industri berbasis IoT Sensor")
st.markdown("---")

# ─────────────────────────────────────────────
# KPI CARDS - TOTAL KONSUMSI
# ─────────────────────────────────────────────
st.subheader("📊 KPI Total Konsumsi Energi")

col1, col2, col3, col4 = st.columns(4)

total_all          = df_total["total_kwh"].sum()
total_industrial_a = df_total[df_total["sector"] == "Industrial_A"]["total_kwh"].sum()
total_industrial_b = df_total[df_total["sector"] == "Industrial_B"]["total_kwh"].sum()
total_residential  = df_total[df_total["sector"] == "Residential_C"]["total_kwh"].sum()

with col1:
    st.metric("⚡ Total Keseluruhan", f"{total_all:,.0f} kWh")
with col2:
    st.metric("🏭 Industrial A", f"{total_industrial_a:,.0f} kWh")
with col3:
    st.metric("🏭 Industrial B", f"{total_industrial_b:,.0f} kWh")
with col4:
    st.metric("🏠 Residential C", f"{total_residential:,.0f} kWh")

st.markdown("---")

# ─────────────────────────────────────────────
# GRAFIK 1 - Total Konsumsi per Sektor (Bar)
# ─────────────────────────────────────────────
st.subheader("🏭 Total Konsumsi Energi per Sektor")

fig_bar = px.bar(
    df_total_filtered,
    x="sector",
    y="total_kwh",
    color="sector",
    title=f"Total Konsumsi Energi - {selected_sector}",
    labels={"total_kwh": "Total kWh", "sector": "Sektor"},
    color_discrete_sequence=px.colors.qualitative.Set2
)
fig_bar.update_layout(showlegend=False, height=400)
st.plotly_chart(fig_bar, use_container_width=True)

st.markdown("---")

# ─────────────────────────────────────────────
# GRAFIK 2 - Line Chart Agregasi 10 Menit
# ─────────────────────────────────────────────
st.subheader("⏱️ Konsumsi Energi per 10 Menit")

df_time_plot = df_time_filtered.copy()
df_time_plot["window_start"] = pd.to_datetime(df_time_plot["window_start"])

fig_line = px.line(
    df_time_plot,
    x="window_start",
    y="total_kwh",
    color="sector",
    title=f"Tren Konsumsi Energi (Agregasi 10 Menit) - {selected_sector}",
    labels={"window_start": "Waktu", "total_kwh": "Total kWh", "sector": "Sektor"},
    markers=True
)
fig_line.update_layout(height=420)
st.plotly_chart(fig_line, use_container_width=True)

st.markdown("---")

# ─────────────────────────────────────────────
# GRAFIK 3 - Konsumsi per Jam
# ─────────────────────────────────────────────
st.subheader("🕐 Konsumsi Energi per Jam")

fig_hour = px.bar(
    df_ml_filtered,
    x="hour",
    y="total_kwh",
    color="sector",
    barmode="group",
    title=f"Konsumsi Energi Berdasarkan Jam - {selected_sector}",
    labels={"hour": "Jam", "total_kwh": "Total kWh", "sector": "Sektor"}
)
fig_hour.update_layout(height=400)
st.plotly_chart(fig_hour, use_container_width=True)

st.markdown("---")

# ─────────────────────────────────────────────
# AI PREDICTION - LINEAR REGRESSION
# ─────────────────────────────────────────────
st.subheader("🤖 AI Prediction - Linear Regression")
st.markdown("Prediksi konsumsi energi berdasarkan jam menggunakan **Linear Regression**.")

# Siapkan data training
df_ml_agg = df_ml.groupby("hour")["total_kwh"].sum().reset_index()
X = df_ml_agg[["hour"]].values
y = df_ml_agg["total_kwh"].values

# Train model
model = LinearRegression()
model.fit(X, y)

# Step 1: buat range jam dari data
hours_range = np.arange(
    int(df_ml_agg["hour"].min()),
    int(df_ml_agg["hour"].max()) + 1
)
hours_pred = hours_range.reshape(-1, 1)

# Step 2: prediksi dulu
y_pred = model.predict(hours_pred)

# Step 3: baru buat DataFrame
df_pred = pd.DataFrame({
    "hour": hours_range,
    "predicted_kwh": y_pred
})

# Plot Actual vs Predicted
fig_ai = go.Figure()

fig_ai.add_trace(go.Scatter(
    x=df_ml_agg["hour"],
    y=df_ml_agg["total_kwh"],
    mode="markers+lines",
    name="📍 Aktual",
    marker=dict(size=10, color="#2196F3"),
    line=dict(color="#2196F3", dash="dot")
))

fig_ai.add_trace(go.Scatter(
    x=df_pred["hour"],
    y=df_pred["predicted_kwh"],
    mode="lines",
    name="🤖 Prediksi (Linear Regression)",
    line=dict(color="#FF5722", width=3)
))

fig_ai.update_layout(
    title="Prediksi Konsumsi Energi per Jam (Linear Regression)",
    xaxis_title="Jam",
    yaxis_title="Total kWh",
    height=420,
    legend=dict(orientation="h", yanchor="bottom", y=1.02)
)
st.plotly_chart(fig_ai, use_container_width=True)

# Info model
col_a, col_b = st.columns(2)
with col_a:
    st.info(f"📐 **Koefisien (slope):** {model.coef_[0]:,.2f}")
with col_b:
    st.info(f"📌 **Intercept:** {model.intercept_:,.2f}")

# ─────────────────────────────────────────────
# ANALISIS JAM KONSUMSI TERTINGGI
# ─────────────────────────────────────────────
st.markdown("---")
st.subheader("🔍 Analisis Jam Konsumsi Tertinggi")

df_hour_total = df_ml.groupby("hour")["total_kwh"].sum().reset_index()
jam_tertinggi = df_hour_total.loc[df_hour_total["total_kwh"].idxmax()]
jam_terendah  = df_hour_total.loc[df_hour_total["total_kwh"].idxmin()]

col_x, col_y = st.columns(2)
with col_x:
    st.success(f"⬆️ **Jam Konsumsi TERTINGGI:** Jam {int(jam_tertinggi['hour']):02d}:00 → {jam_tertinggi['total_kwh']:,.0f} kWh")
with col_y:
    st.warning(f"⬇️ **Jam Konsumsi TERENDAH:** Jam {int(jam_terendah['hour']):02d}:00 → {jam_terendah['total_kwh']:,.0f} kWh")

# Tabel lengkap
with st.expander("📋 Lihat Detail Konsumsi per Jam"):
    df_display = df_hour_total.copy()
    df_display.columns = ["Jam", "Total kWh"]
    df_display["Jam"] = df_display["Jam"].apply(lambda x: f"{int(x):02d}:00")
    df_display["Total kWh"] = df_display["Total kWh"].apply(lambda x: f"{x:,.2f}")
    st.dataframe(df_display, use_container_width=True)

st.markdown("---")
st.caption("⚡ Smart Energy Consumption Analytics | Pipeline: IoT Sensor → Spark ETL → Parquet → AI → Dashboard")