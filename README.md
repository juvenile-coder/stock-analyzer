# 📈 AI Stock Analyzer - Analisis Saham Indonesia

Sebuah aplikasi Python untuk menganalisis saham-saham Indonesia menggunakan teknikal analysis untuk mengidentifikasi peluang trading dan swing trading.

## 🎯 Gambaran Proyek

Aplikasi ini dirancang untuk menganalisis saham-saham yang terafiliasi dengan IDX (Indonesia Stock Exchange) menggunakan indikator teknikal untuk memberikan rekomendasi trading berdasarkan kondisi uptrend.

### 🔍 Teknik Analisis yang Digunakan

1. **Trend Analysis**
   - Moving Average (MA20, MA50, MA200)
   - Exponential Moving Average (EMA12, EMA26)
   - Price vs Moving Average comparison

2. **Momentum Indicators**
   - RSI (Relative Strength Index) - 14 periode
   - MACD (Moving Average Convergence Divergence)
   - Stochastic Oscillator

3. **Volume Analysis**
   - Volume vs Volume Moving Average (20 hari)
   - Volume Ratio untuk konfirmasi trend

4. **Support & Resistance**
   - Level support (20-day low)
   - Level resistance (20-day high)

## 🚀 Instalasi dan Setup

### Prerequisites
- Python 3.8 atau lebih tinggi
- pip (Python package manager)

### Step-by-Step Installation

1. **Clone atau Download Project**
   ```bash
   # Jika menggunakan git
   git clone <repository-url>
   cd stock-analyzer
   
   # Atau download manual dan extract ke folder stock-analyzer
   ```

2. **Buat Virtual Environment (Recommended)**
   ```bash
   # Untuk Windows
   python -m venv stock_env
   stock_env\Scripts\activate
   
   # Untuk macOS/Linux
   python3 -m venv stock_env
   source stock_env/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install yfinance pandas numpy openpyxl requests
   ```

4. **Verifikasi Instalasi**
   ```bash
   python -c "import yfinance, pandas, numpy; print('✅ Semua dependencies terinstall dengan baik!')"
   ```

## 📊 Cara Menggunakan

### 1. Menjalankan Analisis Dasar
```bash
python stock_analyzer.py
```

Aplikasi akan:
- ✅ Mendownload data saham terbaru
- ✅ Menghitung indikator teknikal
- ✅ Menganalisis trend strength
- ✅ Menghasilkan rekomendasi
- ✅ Menyimpan hasil ke file Excel

### 2. File Output yang Dihasilkan

- `analisis_saham.xlsx` - File Excel dengan formatting warna
- `analisis_saham.csv` - Backup dalam format CSV

### 3. Membaca Hasil Analisis

#### Kolom dalam Output:
- **Symbol**: Kode saham
- **Nama Perusahaan**: Nama emiten
- **Harga (Rp)**: Harga penutupan terakhir
- **Perubahan (%)**: Perubahan harga harian
- **Volume**: Volume transaksi
- **Volume Ratio**: Rasio volume vs rata-rata
- **MA20**: Moving Average 20 hari
- **RSI**: Relative Strength Index
- **MACD**: MACD line
- **Trend Score**: Skor trend 0-10
- **Rekomendasi**: STRONG BUY/BUY/HOLD/AVOID
- **Kondisi**: Kondisi teknikal yang terpenuhi

### 4. Interpretasi Warna di Excel

| Warna | Arti | Kondisi |
|-------|------|---------|
| 🟢 Hijau Tua | STRONG BUY | Trend Score ≥ 7 |
| 🟢 Hijau Muda | BUY | Trend Score 5-6 |
| 🟡 Kuning | HOLD | Trend Score 3-4 |
| 🔴 Merah | AVOID | Trend Score < 3 |

## 🔧 Konfigurasi Lanjutan

### Mengubah Daftar Saham
Edit bagian `self.stocks` dalam class `StockAnalyzer`:

```python
self.stocks = {
    'BBCA.JK': 'Bank Central Asia',
    'BBRI.JK': 'Bank Rakyat Indonesia',
    # Tambahkan saham lain yang ingin dianalisis
}
```

### Mengubah Parameter Analisis
Edit fungsi `calculate_trend_strength` untuk mengubah bobot analisis:

```python
# Current weights:
# - Price vs MA: 40%
# - RSI: 30% 
# - MACD: 20%
# - Volume: 10%
```

### Periode Data
Ubah parameter period dalam `get_stock_data_robust`:
```python
# Pilihan: '1mo', '3mo', '6mo', '1y', '2y'
stock = yf.download(symbol, period='1y', progress=False, auto_adjust=True)
```

## 📈 Interpretasi Hasil

### Trend Score Guide
- **9-10**: Trend sangat kuat, konfirmasi multiple indikator
- **7-8**: Trend kuat, peluang bagus untuk entry
- **5-6**: Trend moderat, perlu konfirmasi tambahan
- **3-4**: Trend lemah, tunggu konfirmasi lebih lanjut
- **0-2**: Trend tidak jelas atau bearish

### RSI Interpretation
- **> 70**: Overbought, potential reversal
- **50-70**: Bullish momentum
- **30-50**: Bearish momentum  
- **< 30**: Oversold, potential bounce

### Volume Confirmation
- **> 1.5x**: Strong volume confirmation
- **1.0-1.5x**: Normal volume
- **< 0.5x**: Weak volume, lack of confirmation

## 🛠 Troubleshooting

### Common Issues

1. **Data tidak terdownload**
   - Periksa koneksi internet
   - Coba jalankan ulang aplikasi
   - Pastikan kode saham benar (harus berakhiran .JK)

2. **Error RSI calculation**
   - Aplikasi punya multiple fallback methods
   - Secara otomatis akan menggunakan metode alternatif

3. **Excel tidak terbuka**
   - Pastikan Microsoft Excel terinstall
   - Atau gunakan file CSV sebagai alternatif

4. **Module not found errors**
   - Pastikan virtual environment aktif
   - Jalankan `pip install` ulang

### Performance Tips

- Untuk analisis lebih cepat, kurangi periode data (3mo instead of 1y)
- Nonaktifkan volume analysis jika tidak diperlukan
- Gunakan saham yang lebih sedikit untuk testing

## 📚 Penjelasan Teknikal

### Algoritma Trend Scoring
```python
# Formula Trend Score:
trend_score = (
    price_vs_ma_score +    # 40%
    rsi_score +            # 30%
    macd_score +           # 20%
    volume_score           # 10%
)
```

### Data Sources
- **Primary**: Yahoo Finance API (yfinance)
- **Fallback**: Yahoo Chart API langsung
- **Update**: Real-time data trading terbaru

### Risk Management
⚠️ **Disclaimer**: Aplikasi ini hanya untuk analisis teknikal. Lakukan riset fundamental dan konsultasi dengan profesional sebelum investasi.

## 🔄 Update dan Maintenance

### Menambah Fitur Baru
1. Edit class `StockAnalyzer`
2. Tambah indikator teknikal baru di `calculate_technical_indicators`
3. Update scoring logic di `calculate_trend_strength`

### Update Dependencies
```bash
# Update semua packages
pip install --upgrade yfinance pandas numpy openpyxl

# Check untuk updates
pip list --outdated
```

## 📞 Support

Jika mengalami masalah:
1. Check troubleshooting section di atas
2. Pastikan semua dependencies terinstall
3. Coba dengan virtual environment baru
4. Check issue di repository (jika ada)

---

**Happy Analyzing!** 🚀📊

Aplikasi ini akan terus dikembangkan untuk memberikan analisis saham Indonesia yang lebih akurat dan komprehensif.