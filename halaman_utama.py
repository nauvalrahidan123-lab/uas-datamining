import pandas as pd
import streamlit as st
from model_utils import load_clustering_artifacts
from theme import get_theme_tokens

_, metrics = load_clustering_artifacts()
best = metrics["model_comparison"][0]
t = st.session_state.get("theme_tokens") or get_theme_tokens()

# Row 1: Asymmetric Architectural Hero Bento (7.5 : 4.5)
hero_l, hero_r = st.columns([7.5, 4.5], gap="medium")

with hero_l:
    st.markdown(
        """
        <div class="bento-card" style="height: 100%;">
            <span class="mono-pill">UNSUPERVISED LEARNING · UCI DATASET #165</span>
            <h1 class="display-serif">Pemetaan Cerdas Segmen Campuran Beton</h1>
            <p style="margin-bottom: 0;">
                <b>MONOLITH</b> mengelompokkan <b>1.005 formulasi beton unik</b> dari dataset
                <i>Concrete Compressive Strength</i> ke dalam <b>5 kelas rekayasa sipil</b>
                berbasis algoritma <code>K-Means (K = 5)</code> terstandarisasi — dirancang untuk
                membantu insinyur mengidentifikasi karakter mutu campuran sebelum uji tekan laboratorium.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with hero_r:
    st.markdown(
        f"""
        <div class="bento-card" style="height: 100%;">
            <div class="mono-kicker" style="margin-bottom: 0.65rem;">● RINGKASAN ARSITEKTUR MODEL</div>
            <div class="spec-row">
                <span class="spec-key">Model Terpilih</span>
                <span class="spec-val" style="color: {t['accent']} !important;">K-Means (K=5)</span>
            </div>
            <div class="spec-row">
                <span class="spec-key">Pra-Pemrosesan</span>
                <span class="spec-val">StandardScaler</span>
            </div>
            <div class="spec-row">
                <span class="spec-key">Silhouette Score</span>
                <span class="spec-val">{best['silhouette']:.4f}</span>
            </div>
            <div class="spec-row">
                <span class="spec-key">Davies-Bouldin</span>
                <span class="spec-val">{best['davies_bouldin']:.4f}</span>
            </div>
            <div class="spec-row">
                <span class="spec-key">Calinski-Harabasz</span>
                <span class="spec-val">{best['calinski_harabasz']:.2f}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Row 2: 4 Tactile KPI Bento Tiles
k1, k2, k3, k4 = st.columns(4, gap="medium")
k1.metric("Formulasi Unik", f"{metrics['dataset_rows_clean']:,}", "25 duplikat dibersihkan")
k2.metric("Segmen Cluster", f"{metrics['best_k']} Kelas", "Optimal Elbow + Silhouette")
k3.metric("Fitur Clustering", f"{metrics['n_features']} Atribut", "7 bahan + umur curing")
k4.metric("Variansi PCA 2D", f"{metrics['pca_total_variance_pct']:.1f}%", "Proyeksi 2 dimensi")

st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)

# Row 3: Business Problem & Data Problem Bento
b_left, b_right = st.columns(2, gap="medium")

with b_left:
    st.markdown(
        """
        <div class="bento-card">
            <div class="mono-kicker">01 · BUSINESS PROBLEM</div>
            <h4>Tantangan Segmentasi Campuran Beton</h4>
            <p>
                Pada industri beton siap pakai (<i>ready-mix concrete</i>) dan konstruksi sipil,
                kombinasi semen, terak tanur tinggi, abu terbang, air, aditif superplasticizer,
                agregat, serta umur perawatan membentuk hubungan mutu yang sangat non-linear.
                Diperlukan sistem pengelompokan otomatis untuk memetakan resep campuran ke kelas
                peruntukannya — seperti <b>HPC Mutu Tinggi</b>, <b>Eco Fly-Ash</b>,
                <b>High-Slag Tahan Sulfat</b>, <b>Konvensional OPC</b>, hingga <b>Hidrasi Jangka Panjang</b>
                — sebelum pengujian destruktif dilakukan di laboratorium.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with b_right:
    st.markdown(
        """
        <div class="bento-card">
            <div class="mono-kicker">02 · DATA PROBLEM</div>
            <h4>Karakteristik Data & Strategi Clustering</h4>
            <p>
                Dataset <b>Concrete Compressive Strength (UCI #165)</b> memuat 1.030 baris dan
                9 fitur numerik tanpa <i>missing values</i>, dengan 25 duplikat identik yang dibersihkan
                menjadi <b>1.005 formulasi unik</b>. Karena rentang satuan sangat timpang
                (<code>Superplasticizer</code> 0–32,2 kg/m³ vs <code>Coarse_Aggregate</code> 801–1.145 kg/m³),
                8 fitur campuran + umur dinormalisasi dengan <code>StandardScaler</code> sebelum
                clustering, sedangkan <code>Compressive_Strength</code> (MPa) digunakan sebagai
                profil mutu historis tiap cluster.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Row 4: Profil 5 Cluster & Kamus Fitur
st.markdown('<div class="mono-kicker">03 · PROFIL SEGMEN HASIL CLUSTERING</div>', unsafe_allow_html=True)
st.subheader("Matriks 5 Kelas Campuran Beton")

rows = []
for cid, prof in metrics["cluster_profiles"].items():
    rows.append(
        {
            "Cluster": f"C{cid}",
            "Nama Segmen": prof["name"],
            "Kelas": prof["grade"],
            "Jumlah": f"{prof['count']} ({prof['share_pct']}%)",
            "Rata-Rata Kuat Tekan (MPa)": prof["mean_strength"],
            "Semen (kg/m³)": prof["feature_means"]["Cement"],
            "Rasio Air/Semen": prof["mean_wc_ratio"],
        }
    )
st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

with st.expander("📖 Kamus Lengkap Fitur Dataset (8 Fitur Input Clustering + 1 Benchmark Mutu)"):
    feature_dict = pd.DataFrame(
        [
            ("Cement", "kg/m³", "Input Clustering", "Semen Portland sebagai bahan pengikat utama"),
            ("Blast_Furnace_Slag", "kg/m³", "Input Clustering", "Terak tanur tinggi penambah ketahanan sulfat & korosi"),
            ("Fly_Ash", "kg/m³", "Input Clustering", "Abu terbang batu bara untuk efisiensi semen & ramah lingkungan"),
            ("Water", "kg/m³", "Input Clustering", "Air pencampur untuk reaksi hidrasi dan kelecakan"),
            ("Superplasticizer", "kg/m³", "Input Clustering", "Aditif pengurang air sekaligus peningkat mutu tekan"),
            ("Coarse_Aggregate", "kg/m³", "Input Clustering", "Agregat kasar (batu pecah/kerikil) penopang struktur"),
            ("Fine_Aggregate", "kg/m³", "Input Clustering", "Agregat halus (pasir) pengisi rongga antar agregat"),
            ("Age", "Hari (1–365)", "Input Clustering", "Umur perawatan (curing) beton sebelum uji tekan"),
            ("Compressive_Strength", "MPa", "Benchmark Historis", "Kuat tekan uji lab untuk profil mutu tiap cluster"),
        ],
        columns=["Nama Kolom", "Satuan", "Peran", "Deskripsi"],
    )
    st.dataframe(feature_dict, use_container_width=True, hide_index=True)
