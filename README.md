<<<<<<< HEAD
# Sistem Klasifikasi Kualitas Daun Sereh Berbasis Fuzzy Logic

## Struktur Proyek
```
sereh-fuzzy-web/
│
├── app.py                # Web Flask utama
├── fuzzy_logic.py         # Fuzzifikasi, rule, defuzzifikasi
├── image_features.py      # Ekstraksi kehijauan, kekuningan, brightness
├── static/uploads/        # Tempat gambar yang diupload disimpan
├── templates/
│   ├── index.html         # Halaman upload
│   └── result.html        # Halaman hasil
└── README.md
```

## Cara Install

1. Pastikan Python 3.8+ sudah terinstall.
2. Install library yang dibutuhkan:
```bash
pip install flask pillow
```

## Cara Menjalankan

```bash
python app.py
```

Lalu buka browser ke:
```
http://127.0.0.1:5000
```

## Cara Pakai

1. Buka halaman utama.
2. Upload foto daun sereh (format jpg/jpeg/png).
3. Klik "Analisis Gambar".
4. Sistem akan menampilkan:
   - Nilai fitur (kehijauan, kekuningan, brightness)
   - Skor kualitas (0-100)
   - Label hasil: Layak / Kurang Layak / Tidak Layak

## Alur Sistem

```
Upload Gambar
   ↓
Ekstraksi Fitur (image_features.py)
   - Kehijauan
   - Kekuningan
   - Brightness
   ↓
Fuzzifikasi (fuzzy_logic.py)
   ↓
Evaluasi Rule (14 rule IF-THEN)
   ↓
Defuzzifikasi (weighted average)
   ↓
Skor + Label Kualitas
   ↓
Ditampilkan di result.html
```

## Catatan Teknis

- Ekstraksi warna memakai konversi HSV dari Pillow (tanpa OpenCV) agar instalasi tetap ringan.
- Fuzzy memakai metode Mamdani sederhana dengan operator MIN untuk rule
  dan defuzzifikasi weighted average terhadap titik representatif tiap
  kategori output (Tidak Layak=20, Kurang Layak=50, Layak=85).
- Jika ingin akurasi ekstraksi warna lebih baik, bisa diganti ke OpenCV
  (`cv2`) untuk deteksi warna yang lebih presisi.
=======
# fuzzy-sereh-classification
>>>>>>> fa723ef0fd77c434dd4adeab6b0f7e29c86a3211
