# Coupora

Aplikasi web untuk memprediksi penerimaan kupon dan merekomendasikan jenis kupon yang paling mungkin diterima.
Model: Gradient Boosting (akurasi data uji 76,33%, ROC-AUC 0,833), dilatih pada dataset
In-Vehicle Coupon Recommendation (UCI Machine Learning Repository).

Final Project Pembelajaran Mesin · Nicole Livesta (2455301148) · Politeknik Caltex Riau

## Struktur

```
app.py                 halaman utama dan navigasi sidebar
core.py                memuat model, label Bahasa Indonesia, form input, prediksi
ui.py                  tema warna, CSS, dan komponen tampilan
coupon_features.py     fungsi feature engineering (wajib ada agar model bisa dimuat)
coupon_model.joblib    model final dari notebook (Bagian 9)
model_info.json        pilihan input, nilai default, dan hasil evaluasi
views/                 enam halaman: beranda, prediksi, rekomendasi, evaluasi, tentang data, profil
assets/                foto profil dan ikon
.streamlit/config.toml tema Streamlit
requirements.txt       pustaka (versi scikit-learn harus sama dengan Colab)
```

## Menjalankan di komputer

```
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud

1. Upload seluruh isi folder ini ke repository GitHub publik (misalnya `coupora`).
2. Buka https://share.streamlit.io, masuk dengan akun GitHub, pilih **Create app**.
3. Pilih repository, branch `main`, dan main file `app.py`.
4. Buka **Advanced settings**, pilih **Python 3.12**, lalu **Deploy**.
