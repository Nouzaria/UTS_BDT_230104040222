# ⚡ Smart Energy Consumption Analytics

> **Studi Kasus:** Perusahaan listrik memonitor konsumsi energi dari beberapa kawasan industri menggunakan sensor digital berbasis IoT untuk memprediksi lonjakan konsumsi listrik.

---

## 📌 Deskripsi Proyek

Proyek ini merupakan implementasi pipeline analitik konsumsi energi berbasis **IoT Sensor**, menggunakan **PySpark** sebagai engine ETL, **Parquet** sebagai format penyimpanan, dan **Streamlit + Plotly** sebagai dashboard interaktif. Model **Linear Regression** digunakan untuk memprediksi konsumsi energi berdasarkan jam.

---

## 🔄 Pipeline

```
Energy Sensor → Spark ETL → Parquet Warehouse → AI Forecasting → Dashboard
```

---

## 🗂️ Struktur Proyek

```
smart_energy/
├── engine.py            # PySpark ETL Script
├── dashboard.py         # Streamlit Dashboard
├── output/
│   ├── energy_total/    # Total konsumsi per sektor (Parquet)
│   ├── energy_time/     # Agregasi 10 menit (Parquet)
│   └── ml_energy/       # Dataset AI per jam (Parquet)
└── README.md
```

---

## ⚙️ Teknologi yang Digunakan

| Teknologi | Fungsi |
|-----------|--------|
| PySpark | ETL & pemrosesan data besar |
| Parquet | Format penyimpanan kolumnar |
| Streamlit | Framework dashboard interaktif |
| Plotly | Visualisasi grafik dinamis |
| Scikit-learn | Linear Regression (AI Prediction) |
| Python | Bahasa pemrograman utama |

---

## 📋 Tugas Praktikum

### 1. Generate Data
Data sensor IoT di-generate secara simulasi dengan field berikut:

| Field | Keterangan |
|-------|------------|
| `timestamp` | Waktu pencatatan sensor |
| `sector` | Kawasan industri (`Industrial_A`, `Industrial_B`, `Residential_C`) |
| `power_usage` | Konsumsi energi (100–1000 kWh, random) |

- Durasi: **150 menit**
- Jumlah sektor: **3 sektor**

### 2. Spark Processing

Tiga tahapan pemrosesan menggunakan PySpark:

1. **Total konsumsi energi per sektor** → disimpan ke `output/energy_total`
2. **Agregasi konsumsi tiap 10 menit** → disimpan ke `output/energy_time`
3. **Dataset AI berdasarkan hour** → disimpan ke `output/ml_energy`

### 3. Simpan ke Parquet

Semua hasil processing disimpan dalam format **Parquet** (bukan CSV) menggunakan **Absolute Path**.

### 4. Dashboard (Streamlit)

Fitur dashboard:
- 🔽 Dropdown filter sektor
- 📊 KPI total konsumsi energi (4 metrik)
- 📈 Grafik line chart agregasi 10 menit
- 🕐 Grafik bar konsumsi per jam
- 🤖 AI Prediction menggunakan Linear Regression

### 5. AI Prediction

- Algoritma: **Linear Regression**
- Input: Jam (`hour`)
- Output: Prediksi konsumsi energi (kWh)
- Visualisasi: Grafik Aktual vs Prediksi

---

## 🚀 Cara Menjalankan

### Prasyarat

```bash
pip install pyspark streamlit plotly pandas scikit-learn pyarrow
```

### Step 1 — Jalankan Engine (ETL)

```bash
python engine.py
```

Output yang dihasilkan:
```
✅ Spark Session berhasil dibuat!
✅ Data berhasil digenerate: 450 baris
✅ [energy_total] tersimpan ke: .../output/energy_total
✅ [energy_time] tersimpan ke: .../output/energy_time
✅ [ml_energy] tersimpan ke: .../output/ml_energy
🎉 Engine selesai! Semua file Parquet berhasil dibuat.
```

### Step 2 — Jalankan Dashboard

```bash
streamlit run dashboard.py
```

Akses di browser: `http://localhost:8501`

---

## ✅ Checklist Validasi

| No | Validasi | Status |
|----|----------|--------|
| 1 | Spark berhasil dijalankan | ✅ |
| 2 | File parquet berhasil dibuat | ✅ |
| 3 | Dashboard Streamlit berjalan | ✅ |
| 4 | Grafik Plotly tampil | ✅ |
| 5 | Prediksi AI berjalan | ✅ |
| 6 | Filter sidebar berfungsi | ✅ |

---

## 📊 Rubrik Penilaian

| Aspek | Skor 1 | Skor 2 | Skor 3 | Skor 4 |
|-------|--------|--------|--------|--------|
| Data Pipeline | Gagal | Sebagian berjalan | Berhasil | Optimal & Clean |
| Spark Processing | Error | Agregasi kurang tepat | Berhasil | Efisien & Rapi |
| Parquet Integration | Tidak ada | Corrupt | Terbaca | Optimal |
| Dashboard UI | Blank | Statis | Interaktif | Profesional |
| Machine Learning | Tidak ada | Error | Berhasil prediksi | Visualisasi optimal |

---

## 📌 Catatan Penting

- ✅ Wajib menggunakan: **PySpark**, **Parquet**, **Streamlit**, **Plotly**, **Linear Regression**
- ❌ Tidak diperbolehkan menggunakan **CSV** sebagai output utama
- 📁 Wajib menggunakan **Absolute Path**

---

## 👤 Author

**Achmad Fauzil 'Adhim**  
Lokal TI23A - Teknologi Informasi
Universitas Islam Negeri Antasari Banjarmasin