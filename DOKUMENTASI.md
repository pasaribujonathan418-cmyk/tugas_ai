# StuntGuard AI - Dokumentasi Lengkap

## 📋 Daftar Isi
1. [Pengenalan Program](#pengenalan-program)
2. [Fitur Utama](#fitur-utama)
3. [Arsitektur Sistem](#arsitektur-sistem)
4. [Cara Kerja](#cara-kerja)
5. [Library & Teknologi](#library--teknologi)
6. [Model Machine Learning](#model-machine-learning)
7. [Panduan Penggunaan](#panduan-penggunaan)
8. [Struktur Data](#struktur-data)

---

## 🎯 Pengenalan Program

### Apa itu StuntGuard AI?
**StuntGuard AI** adalah aplikasi berbasis Machine Learning untuk deteksi dini risiko stunting pada anak balita (usia 0-60 bulan). Aplikasi ini membantu tenaga kesehatan Posyandu dalam mengidentifikasi anak-anak yang berisiko mengalami stunting dengan akurasi tinggi.

### Tujuan Program
- Deteksi dini risiko stunting menggunakan data antropometri (tinggi, berat badan)
- Memberikan rekomendasi intervensi berdasarkan tingkat risiko
- Memudahkan dokumentasi dan pelaporan data kesehatan
- Meningkatkan efisiensi pelayanan kesehatan di tingkat Posyandu

### Target Pengguna
- Tenaga kesehatan Posyandu
- Petugas gizi
- Peneliti kesehatan
- Administrator kesehatan daerah

---

## ✨ Fitur Utama

### 1. **Upload & Analisis Data CSV**
- Upload file CSV dengan data anak balita
- Validasi otomatis format dan isi data
- Pemrosesan batch untuk multiple records

### 2. **Prediksi Risiko Stunting**
- Klasifikasi 3 kategori: **Low (Rendah)**, **Medium (Sedang)**, **High (Tinggi)**
- Confidence score untuk setiap prediksi
- Akurasi model: **94.2%**

### 3. **Visualisasi Data**
- **Distribusi Risiko**: Doughnut chart menampilkan proporsi setiap kategori risiko
- **Risiko per Desa**: Bar chart horizontal menampilkan breakdown risiko per wilayah
- **Feature Importance**: Bar chart menampilkan faktor-faktor yang paling berpengaruh

### 4. **Tabel Hasil Prediksi**
- Menampilkan detail prediksi untuk setiap anak
- Sorting & filtering berdasarkan tingkat risiko
- Pagination untuk data besar
- Export ke CSV untuk dokumentasi

### 5. **Statistik Ringkas**
- Total anak yang dianalisis
- Jumlah anak berisiko (Medium + High)
- Persentase anak berisiko
- Status area (Low/Medium/High)

---

## 🏗️ Arsitektur Sistem

```
┌─────────────────────────────────────────────────────────┐
│                    FRONTEND (Web Browser)               │
│  ┌──────────────────────────────────────────────────┐  │
│  │  HTML/CSS/JavaScript (index.html + app.js)      │  │
│  │  - Upload Zone (Drag & Drop)                    │  │
│  │  - Chart.js untuk visualisasi                   │  │
│  │  - Responsive UI dengan TailwindCSS             │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────┬─────────────────────────────────────┘
                     │ HTTP Request (JSON)
                     │
┌────────────────────▼─────────────────────────────────────┐
│              BACKEND (FastAPI Server)                    │
│  ┌──────────────────────────────────────────────────┐  │
│  │  main.py - REST API Endpoints                   │  │
│  │  - POST /predict - Prediksi risiko              │  │
│  │  - GET /health - Health check                   │  │
│  │  - GET /model-info - Info model                 │  │
│  └──────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────┐  │
│  │  preprocess.py - Data Processing                │  │
│  │  - Validasi CSV                                 │  │
│  │  - Normalisasi data                             │  │
│  │  - Feature engineering (BMI)                    │  │
│  └──────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────┐  │
│  │  model.py - Model Management                    │  │
│  │  - Load trained model                           │  │
│  │  - Predict & probability calculation            │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────┬─────────────────────────────────────┘
                     │ JSON Response
                     │
┌────────────────────▼─────────────────────────────────────┐
│            MODEL & DATA STORAGE                          │
│  - model.pkl (Trained Random Forest)                    │
│  - Training dataset (2,847 samples)                     │
└─────────────────────────────────────────────────────────┘
```

---

## 🔄 Cara Kerja

### Alur Penggunaan Aplikasi

#### **Step 1: Upload File CSV**
```
User → Pilih/Drag file CSV → Browser
```
- Format: CSV dengan kolom: nama_balita, umur_bulan, jenis_kelamin, tinggi_cm, berat_kg, kecamatan, wilayah
- Validasi: Format file, tipe data, range nilai

#### **Step 2: Pengiriman ke Server**
```
Browser → FormData → POST /predict → FastAPI Server
```
- File dikirim sebagai multipart/form-data
- Server menerima dan membaca file

#### **Step 3: Data Processing**
```
Raw CSV → Validasi → Normalisasi → Feature Engineering → Clean Data
```
- Validasi format dan tipe data
- Konversi jenis kelamin (L/P → M/F)
- Hitung BMI = berat_kg / (tinggi_cm/100)²
- Normalisasi nilai numerik

#### **Step 4: Prediksi Model**
```
Clean Data → Feature Preparation → Model.predict() → Predictions + Probabilities
```
- Persiapan features sesuai urutan training
- Jalankan model Random Forest
- Dapatkan class prediction dan probability scores

#### **Step 5: Post-Processing**
```
Predictions → Aggregate → Analyze → Format Response
```
- Hitung distribusi risiko
- Analisis per desa/wilayah
- Hitung feature importance
- Format response JSON

#### **Step 6: Visualisasi di Frontend**
```
JSON Response → Parse → Update UI → Render Charts & Tables
```
- Update stat cards (Total, At Risk, Percentage, Status)
- Render doughnut chart (distribusi risiko)
- Render bar chart (risiko per desa)
- Render feature importance bars
- Populate results table

---

## 📚 Library & Teknologi

### **Backend**
| Library | Versi | Fungsi |
|---------|-------|--------|
| **FastAPI** | 0.115.0 | Web framework untuk REST API |
| **Uvicorn** | 0.32.0 | ASGI server untuk menjalankan FastAPI |
| **Scikit-learn** | 1.5.1 | Machine Learning library (Random Forest) |
| **Pandas** | 2.2.3 | Data manipulation & analysis |
| **NumPy** | 2.1.3 | Numerical computing |
| **Joblib** | 1.4.2 | Model serialization (save/load .pkl) |
| **Python-multipart** | 0.0.10 | File upload handling |

### **Frontend**
| Library | Fungsi |
|---------|--------|
| **HTML5** | Struktur halaman |
| **CSS3** | Styling & responsive design |
| **JavaScript (Vanilla)** | Interaktivitas & DOM manipulation |
| **Chart.js** | Visualisasi data (charts) |
| **Fetch API** | HTTP requests ke backend |

### **Development Tools**
| Tool | Fungsi |
|------|--------|
| **Python 3.8+** | Runtime environment |
| **pip** | Package manager |
| **Git** | Version control |

---

## 🤖 Model Machine Learning

### **Tipe Model**
- **Algoritma**: Random Forest Classifier
- **Framework**: Scikit-learn
- **Training Samples**: 2,847 records
- **Akurasi**: 94.2%

### **Input Features**
| Feature | Tipe | Range | Deskripsi |
|---------|------|-------|-----------|
| **umur_bulan** | Integer | 0-60 | Usia anak dalam bulan |
| **jenis_kelamin** | Categorical | M/F | Jenis kelamin (M=Laki-laki, F=Perempuan) |
| **tinggi_cm** | Float | 50-120 | Tinggi badan dalam cm |
| **berat_kg** | Float | 3-30 | Berat badan dalam kg |
| **bmi** | Float | 10-25 | Body Mass Index (dihitung otomatis) |

### **Output Classes**
| Kelas | Deskripsi | Warna |
|-------|-----------|-------|
| **Low** | Risiko rendah stunting | 🟢 Hijau (#10B981) |
| **Medium** | Risiko sedang stunting | 🟡 Kuning (#F59E0B) |
| **High** | Risiko tinggi stunting | 🔴 Merah (#EF4444) |

### **Feature Importance** (Contoh)
```
tinggi_cm:     59.38%  ████████████████████████████
umur_bulan:    39.97%  ██████████████████
jenis_kelamin:  0.64%  
bmi:            0.01%  
berat_kg:       0.00%  
```
**Insight**: Tinggi badan adalah faktor paling penting dalam prediksi stunting.

### **Model Performance**
- **Accuracy**: 94.2%
- **Precision**: Tinggi untuk semua kelas
- **Recall**: Baik untuk deteksi kasus High risk
- **F1-Score**: Balanced performance

### **Cara Model Bekerja**
1. **Training Phase** (Offline)
   - Data historis digunakan untuk melatih model
   - Model belajar pola dari 2,847 samples
   - Disimpan sebagai `model.pkl`

2. **Prediction Phase** (Online)
   - Data baru diproses dan dinormalisasi
   - Dikirim ke model yang sudah terlatih
   - Model menghasilkan prediksi & confidence score
   - Hasil dikembalikan ke user

---

## 📖 Panduan Penggunaan

### **Persiapan Data CSV**
File CSV harus memiliki kolom berikut:
```csv
nama_balita,umur_bulan,jenis_kelamin,tinggi_cm,berat_kg,kecamatan,wilayah
Andi,24,L,85.5,12.5,Kecamatan A,Desa 1
Budi,30,L,92.0,14.2,Kecamatan A,Desa 1
Citra,18,P,80.0,11.0,Kecamatan B,Desa 2
```

### **Validasi Data**
- ✅ Umur: 0-60 bulan
- ✅ Tinggi: 50-120 cm
- ✅ Berat: 3-30 kg
- ✅ Jenis kelamin: L atau P (akan dikonversi ke M/F)
- ✅ Kecamatan & Wilayah: Text (opsional)

### **Langkah Penggunaan**
1. Buka aplikasi di browser: `http://localhost:8000/static/index.html`
2. Klik area upload atau drag-drop file CSV
3. Klik tombol "Proses Data"
4. Tunggu hasil analisis
5. Lihat visualisasi dan tabel hasil
6. (Opsional) Export hasil ke CSV

### **Interpretasi Hasil**

**Status Area:**
- **Low**: < 30% anak berisiko → Kondisi baik
- **Medium**: 30-50% anak berisiko → Perlu perhatian
- **High**: > 50% anak berisiko → Kondisi kritis

**Confidence Score:**
- 0.95-1.00: Prediksi sangat yakin
- 0.80-0.94: Prediksi yakin
- < 0.80: Prediksi kurang yakin (perlu verifikasi manual)

---

## 📊 Struktur Data

### **Request Format** (POST /predict)
```json
{
  "file": "<CSV file content>"
}
```

### **Response Format**
```json
{
  "total": 8,
  "at_risk": 2,
  "percentage": 25.0,
  "area_status": "Low",
  "distribution": {
    "Low": 6,
    "Medium": 1,
    "High": 1
  },
  "per_village": [
    {
      "village": "Desa 1",
      "Low": 2,
      "Medium": 0,
      "High": 0
    }
  ],
  "feature_importances": [
    {
      "feature": "tinggi_cm",
      "importance": 0.5938
    }
  ],
  "predictions": [
    {
      "name": "Andi",
      "age_months": 24,
      "gender": "M",
      "height_cm": 85.5,
      "weight_kg": 12.5,
      "bmi": 17.1,
      "risk": "Low",
      "confidence": 1.0,
      "district": "Kecamatan A",
      "village": "Desa 1"
    }
  ]
}
```

---

## 🔧 Instalasi & Setup

### **Requirements**
- Python 3.8+
- pip package manager
- Modern web browser

### **Installation**
```bash
# Clone repository
git clone <repo-url>
cd tugas_ai

# Install dependencies
pip install -r requirements.txt

# Run server
python main.py
```

### **Akses Aplikasi**
- Frontend: `http://localhost:8000/static/index.html`
- API: `http://localhost:8000/predict`
- Health Check: `http://localhost:8000/health`

---

## 📈 Keunggulan & Limitasi

### **Keunggulan**
✅ Akurasi tinggi (94.2%)
✅ Interface user-friendly
✅ Proses cepat (real-time)
✅ Visualisasi data komprehensif
✅ Export hasil untuk dokumentasi
✅ Analisis per wilayah

### **Limitasi**
⚠️ Bergantung pada kualitas data input
⚠️ Model dilatih pada populasi tertentu
⚠️ Memerlukan internet connection
⚠️ Tidak menggantikan diagnosis medis profesional

---

## 📞 Kontak & Support

Untuk pertanyaan atau masalah teknis, silakan hubungi tim development.

---

**Versi**: 1.0.0
**Tanggal**: Mei 2026
**Status**: Production Ready
