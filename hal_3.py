import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from model_utils import load_clustering_artifacts
from theme import get_theme_tokens

_, metrics = load_clustering_artifacts()
comp_df = pd.DataFrame(metrics["model_comparison"])
k_df = pd.DataFrame(metrics["k_evaluation"])
t = st.session_state.get("theme_tokens") or get_theme_tokens()

st.markdown('<div class="mono-kicker">MODEL VALIDATION & BENCHMARKING</div>', unsafe_allow_html=True)
st.markdown('<h1 class="display-serif" style="font-size:2.3rem;">Evaluasi & Perbandingan Algoritma Clustering</h1>', unsafe_allow_html=True)
st.caption("Validasi internal terhadap 3 algoritma clustering pada K = 5 serta kurva Elbow & Silhouette Score untuk K = 2 hingga K = 8 sebelum serialisasi model.")

st.subheader("1. Perbandingan 3 Algoritma Clustering (K = 5)")
display_comp = comp_df.rename(
    columns={
        "model": "Algoritma Clustering",
        "k": "K",
        "silhouette": "Silhouette Score (↑ Lebih Baik)",
        "davies_bouldin": "Davies-Bouldin Index (↓ Lebih Baik)",
        "calinski_harabasz": "Calinski-Harabasz Index (↑ Lebih Baik)",
    }
)
st.dataframe(display_comp, use_container_width=True, hide_index=True)

st.success(
    f"**Model Terpilih (`model_concrete_clustering.pkl`):** `{metrics['selected_model']}` "
    f"mencatat performa terbaik pada ketiga metrik validasi internal — Silhouette tertinggi "
    f"(**{comp_df.iloc[0]['silhouette']:.4f}**), Davies-Bouldin terendah (**{comp_df.iloc[0]['davies_bouldin']:.4f}**), "
    f"dan Calinski-Harabasz tertinggi (**{comp_df.iloc[0]['calinski_harabasz']:.2f}**)."
)

st.subheader("2. Kurva Penentuan Jumlah Cluster Optimal (K = 2 s.d. 8)")
c1, c2 = st.columns(2, gap="medium")


def style_eval_ax(ax, fig):
    fig.patch.set_facecolor(t["plot_fig"])
    ax.set_facecolor(t["plot_ax"])
    ax.tick_params(colors=t["plot_text"], labelsize=8.5)
    ax.xaxis.label.set_color(t["plot_text"])
    ax.yaxis.label.set_color(t["plot_text"])
    ax.title.set_color(t["plot_text"])
    ax.grid(True, linestyle="--", alpha=0.25, color=t["plot_grid"])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color(t["plot_grid"])
    ax.spines["left"].set_color(t["plot_grid"])


with c1:
    fig1, ax1 = plt.subplots(figsize=(6.0, 4.0), dpi=120)
    style_eval_ax(ax1, fig1)
    ax1.plot(k_df["k"], k_df["inertia"], marker="o", linewidth=2.4, color=t["accent_2"])
    ax1.axvline(5, color=t["accent"], linestyle="--", linewidth=1.6, label="K Terpilih = 5")
    ax1.set_title("Elbow Method (Within-Cluster SSE / Inertia)", fontsize=10.5, fontweight="bold")
    ax1.set_xlabel("Jumlah Cluster (K)")
    ax1.set_ylabel("Inertia")
    ax1.legend(facecolor=t["plot_fig"], edgecolor=t["plot_grid"], labelcolor=t["plot_text"])
    plt.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)

with c2:
    fig2, ax2 = plt.subplots(figsize=(6.0, 4.0), dpi=120)
    style_eval_ax(ax2, fig2)
    ax2.plot(k_df["k"], k_df["silhouette"], marker="s", linewidth=2.4, color=t["accent"])
    ax2.axvline(5, color=t["accent_2"], linestyle="--", linewidth=1.6, label="K Terpilih = 5")
    ax2.set_title("Silhouette Score vs Jumlah Cluster (K)", fontsize=10.5, fontweight="bold")
    ax2.set_xlabel("Jumlah Cluster (K)")
    ax2.set_ylabel("Silhouette Score")
    ax2.legend(facecolor=t["plot_fig"], edgecolor=t["plot_grid"], labelcolor=t["plot_text"])
    plt.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)

st.markdown(
    """
    <div class="bento-card">
        <div class="mono-kicker">METODOLOGI PEMILIHAN MODEL</div>
        <h4>Alasan K-Means (K = 5) Dipilih untuk Produksi</h4>
        <ul>
            <li><b>Kualitas Klastering Terbaik:</b> Pada <code>K = 5</code>, K-Means mencatat Silhouette Score tertinggi (<code>0.2610</code>), Davies-Bouldin terendah (<code>1.3132</code>), dan Calinski-Harabasz tertinggi (<code>244.03</code>) di antara seluruh kandidat.</li>
            <li><b>Interpretasi Rekayasa Sipil Tajam:</b> Memisahkan secara tegas 5 karakter campuran nyata: <i>HPC Mutu Tinggi</i>, <i>Hidrasi Jangka Panjang (180–365 hari)</i>, <i>Eco Fly-Ash</i>, <i>Konvensional OPC</i>, dan <i>High-Slag Industri</i>.</li>
            <li><b>Stabil untuk Inferensi Live:</b> Pipeline tunggal <code>StandardScaler + KMeans</code> mendukung prediksi cluster sekaligus jarak Euclidean ke seluruh centroid secara cepat dan deterministik.</li>
        </ul>
    </div>
    """,
    unsafe_allow_html=True,
)
