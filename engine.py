"""
Smart Energy Consumption Analytics
engine.py - PySpark ETL Script
"""

import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, sum as spark_sum, window, hour, rand, lit,
    from_unixtime, unix_timestamp, date_trunc
)
from pyspark.sql.types import (
    StructType, StructField, StringType, DoubleType, TimestampType
)
from datetime import datetime, timedelta
import random

# ─────────────────────────────────────────────
# ABSOLUTE PATH (wajib sesuai instruksi praktikum)
# ─────────────────────────────────────────────
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
OUTPUT_ENERGY_TOTAL = os.path.join(BASE_DIR, "output", "energy_total")
OUTPUT_ENERGY_TIME  = os.path.join(BASE_DIR, "output", "energy_time")
OUTPUT_ML_ENERGY    = os.path.join(BASE_DIR, "output", "ml_energy")

# ─────────────────────────────────────────────
# 1. INISIALISASI SPARK SESSION
# ─────────────────────────────────────────────
def create_spark_session():
    spark = SparkSession.builder \
        .appName("SmartEnergyAnalytics") \
        .config("spark.sql.session.timeZone", "UTC") \
        .getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    print("✅ Spark Session berhasil dibuat!")
    return spark

# ─────────────────────────────────────────────
# 2. GENERATE DATA SENSOR (150 menit, 100–1000 kWh)
# ─────────────────────────────────────────────
def generate_energy_data(spark):
    sectors = ["Industrial_A", "Industrial_B", "Residential_C"]
    base_time = datetime(2024, 1, 1, 0, 0, 0)

    records = []
    for minute in range(150):
        timestamp = base_time + timedelta(minutes=minute)
        for sector in sectors:
            power_usage = round(random.uniform(100, 1000), 2)
            records.append((timestamp, sector, power_usage))

    schema = StructType([
        StructField("timestamp", TimestampType(), False),
        StructField("sector",    StringType(),    False),
        StructField("power_usage", DoubleType(), False),
    ])

    df = spark.createDataFrame(records, schema=schema)
    print(f"✅ Data berhasil digenerate: {df.count()} baris")
    df.show(5)
    return df

# ─────────────────────────────────────────────
# 3. SPARK PROCESSING
# ─────────────────────────────────────────────

# 3a. Total konsumsi energi per sektor
def process_energy_total(df):
    df_total = df.groupBy("sector") \
        .agg(spark_sum("power_usage").alias("total_kwh")) \
        .orderBy("sector")

    print("\n📊 Total Konsumsi per Sektor:")
    df_total.show()
    return df_total

# 3b. Agregasi konsumsi tiap 10 menit
def process_energy_time(df):
    df_time = df.groupBy(
        window(col("timestamp"), "10 minutes").alias("time_window"),
        col("sector")
    ).agg(spark_sum("power_usage").alias("total_kwh")) \
     .select(
         col("time_window.start").alias("window_start"),
         col("time_window.end").alias("window_end"),
         col("sector"),
         col("total_kwh")
     ).orderBy("window_start", "sector")

    print("\n⏱️ Agregasi per 10 Menit:")
    df_time.show(10)
    return df_time

# 3c. Dataset AI berdasarkan hour
def process_ml_dataset(df):
    df_ml = df.withColumn("hour", hour(col("timestamp"))) \
        .groupBy("hour", "sector") \
        .agg(spark_sum("power_usage").alias("total_kwh")) \
        .orderBy("hour", "sector")

    print("\n🤖 Dataset AI (per Jam):")
    df_ml.show(10)
    return df_ml

# ─────────────────────────────────────────────
# 4. SIMPAN KE PARQUET
# ─────────────────────────────────────────────
def save_to_parquet(df, path, label):
    df.write.mode("overwrite").parquet(path)
    print(f"✅ [{label}] tersimpan ke: {path}")

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("  Smart Energy Consumption Analytics - Engine")
    print("=" * 50)

    # Init Spark
    spark = create_spark_session()

    # Generate data
    df_raw = generate_energy_data(spark)

    # Processing
    df_total = process_energy_total(df_raw)
    df_time  = process_energy_time(df_raw)
    df_ml    = process_ml_dataset(df_raw)

    # Simpan ke Parquet
    save_to_parquet(df_total, OUTPUT_ENERGY_TOTAL, "energy_total")
    save_to_parquet(df_time,  OUTPUT_ENERGY_TIME,  "energy_time")
    save_to_parquet(df_ml,    OUTPUT_ML_ENERGY,    "ml_energy")

    spark.stop()

    print("\n🎉 Engine selesai! Semua file Parquet berhasil dibuat.")
    print(f"   📁 {OUTPUT_ENERGY_TOTAL}")
    print(f"   📁 {OUTPUT_ENERGY_TIME}")
    print(f"   📁 {OUTPUT_ML_ENERGY}")