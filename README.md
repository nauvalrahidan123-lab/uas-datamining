# ◼️ MONOLITH — Concrete Mix Clustering Intelligence (Streamlit)

Aplikasi web multipage berbasis **Streamlit** dengan pendekatan desain UI/UX tren **2026** (*Expressive Architectural Minimalism*, *Tactile Bento Grid*, *Neo-Serif + Monospace Typography*, dan *Dual Mode Warm Mineral Light / Obsidian Lab Dark*) untuk proses **Unsupervised Clustering** pada dataset **UCI Concrete Compressive Strength (#165)**.

## Struktur Proyek
- `streamlit_app.py` — Entry point navigasi multipage (`st.navigation`) + switcher tema 2026 Light/Dark
- `theme.py` — Sistem desain 2026 (*dot-grid architectural canvas*, *Bento cards*, *1px hairline borders*, *micro-interactions*, & adaptasi grafik Light/Dark)
- `halaman_utama.py` — Beranda Bento: Business Problem, Data Problem, Telemetri Model, Profil 5 Cluster, & Kamus Fitur
- `hal_1.py` — Eksplorasi Data Interaktif (EDA): filter dinamis, PCA 2D, boxplot kuat tekan, scatter W/C Ratio vs Kuat Tekan, heatmap korelasi, & sampel data
- `hal_2.py` — Simulasi Cluster Beton: layout *split-screen* 7:5, 5 tombol preset cepat, form 2 tab, kartu hasil + *affinity bar*, grafik jarak centroid, expander data input, & disclaimer
- `hal_3.py` — Evaluasi & perbandingan 3 algoritma clustering (*K-Means*, *Bisecting K-Means*, *GMM*) + kurva Elbow & Silhouette (`K = 2..8`)
- `train_model.py` — Skrip pelatihan & serialisasi `model_concrete_clustering.pkl`
- `model_utils.py` — *Auto-Verify & Auto-Heal Model Loader* (tahan perbedaan versi `scikit-learn`/`numpy`)
- `dataset/concrete_data.csv` — Dataset bersih (1.005 formulasi unik dari 1.030 baris awal)
- `.streamlit/config.toml` — Konfigurasi tema Streamlit

## Cara Menjalankan di Lokal
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Cara Deploy ke Streamlit Community Cloud
1. Unggah seluruh isi folder `monolith_concrete_clustering/` ke repositori GitHub publik (termasuk `.streamlit/` dan `dataset/`).
2. Buka [share.streamlit.io](https://share.streamlit.io) → **Create app**.
3. Pilih repositori, branch `main`, dan **Main file path:** `streamlit_app.py`.
4. Di **Advanced settings**, pilih **Python 3.11**, lalu klik **Deploy**.

---

## Ringkasan Jawaban Soal UAS (Siap Salin)

1. **Business Problem:** Industri beton siap pakai (*ready-mix*) dan teknik sipil memerlukan pemetaan sistematis terhadap ratusan variasi komposisi bahan (semen, blast furnace slag, fly ash, air, superplasticizer, agregat kasar/halus, serta umur perawatan) agar setiap formulasi campuran dapat langsung dikenali kelas peruntukannya (HPC mutu tinggi, beton ramah lingkungan Eco Fly-Ash, beton tahan sulfat High-Slag, beton konvensional OPC, atau beton hidrasi jangka panjang) sebelum uji kuat tekan destruktif di laboratorium.
2. **Data Problem:** Dataset *Concrete Compressive Strength* (UCI #165) terdiri atas 1.030 baris dan 9 atribut numerik tanpa missing value; pembersihan 25 duplikat identik menghasilkan 1.005 formulasi unik. Kedelapan fitur komposisi dan umur dinormalisasi menggunakan `StandardScaler` di dalam `Pipeline` agar perbedaan rentang satuan tidak mendominasi jarak Euclidean, sementara `Compressive_Strength` (MPa) digunakan sebagai benchmark mutu historis tiap cluster.
3. **Algoritma Pemodelan & Evaluasi:** Dilakukan perbandingan 3 algoritma clustering pada `K = 5` (*K-Means*, *Bisecting K-Means*, dan *Gaussian Mixture Model*). **K-Means (K = 5)** meraih performa terbaik pada ketiga metrik validasi internal (**Silhouette Score = 0.2610**, **Davies-Bouldin Index = 1.3132**, **Calinski-Harabasz Index = 244.03**) sebelum diserialisasi ke `model_concrete_clustering.pkl`.
4. **Tautan Deployment:**
   - **URL GitHub:** `[Isi URL repositori GitHub Anda di sini]`
   - **URL Streamlit Community Cloud:** `[Isi URL aplikasi Streamlit Cloud Anda di sini]`
