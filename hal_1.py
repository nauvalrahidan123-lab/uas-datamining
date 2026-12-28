import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from model_utils import load_clustered_dataset, load_clustering_artifacts
from theme import get_theme_tokens
from train_model import FEATURES

df = load_clustered_dataset()
_, metrics = load_clustering_artifacts()
profiles = metrics["cluster_profiles"]
t = st.session_state.get("theme_tokens") or get_theme_tokens()
is_dark = t["is_dark"] == "1"

palette_map = {
    p["short_name"]: (p["color_dark"] if is_dark else p["color"])
    for p in profiles.values()
}

st.markdown('<div class="mono-kicker">EXPLORATORY DATA ANALYSIS · INTERACTIVE FILTERS</div>', unsafe_allow_html=True)
st.markdown('<h1 class="display-serif" style="font-size:2.3rem;">Eksplorasi Pola & Sebaran Cluster Beton</h1>', unsafe_allow_html=True)

with st.container(border=True):
    f1, f2, f3 = st.columns([2.2, 1.4, 1.4])
    all_clusters = sorted(df["Cluster_Name"].unique().tolist())
    selected_clusters = f1.multiselect("Segmen Cluster", options=all_clusters, default=all_clusters)
    age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
    age_range = f2.slider("Umur Perawatan (Hari)", age_min, age_max, (age_min, age_max))
    additive_mode = f3.selectbox(
        "Filter Aditif Superplasticizer",
        ["Semua Campuran", "Dengan Superplasticizer (> 0)", "Tanpa Superplasticizer (= 0)"],
    )

filtered = df[
    df["Cluster_Name"].isin(selected_clusters)
    & df["Age"].between(age_range[0], age_range[1])
].copy()

if additive_mode == "Dengan Superplasticizer (> 0)":
    filtered = filtered[filtered["Superplasticizer"] > 0]
elif additive_mode == "Tanpa Superplasticizer (= 0)":
    filtered = filtered[filtered["Superplasticizer"] == 0]

if filtered.empty:
    st.warning("Tidak ada formulasi beton yang cocok dengan kombinasi filter saat ini. Silakan longgarkan filter di atas.")
    st.stop()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Sampel Aktif", f"{len(filtered):,}", f"{len(filtered)/len(df)*100:.1f}% total")
m2.metric("Rata-Rata Kuat Tekan", f"{filtered['Compressive_Strength'].mean():.2f} MPa")
m3.metric("Rata-Rata Semen", f"{filtered['Cement'].mean():.1f} kg/m³")
m4.metric("Rata-Rata W/C Ratio", f"{filtered['WC_Ratio'].mean():.3f}")

st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(
    ["🗺️ Peta Cluster (PCA 2D) & Kuat Tekan", "⚖️ Rasio W/C & Profil Material", "📋 Korelasi & Sampel Data"]
)


def style_axes(ax, fig):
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


with tab1:
    c1, c2 = st.columns([1.2, 1.0], gap="medium")

    with c1:
        st.subheader("Proyeksi PCA 2D Sebaran Cluster")
        X_scaled = StandardScaler().fit_transform(df[FEATURES])
        pca = PCA(n_components=2, random_state=42)
        coords = pca.fit_transform(X_scaled)
        pca_df = df.copy()
        pca_df["PC1"] = coords[:, 0]
        pca_df["PC2"] = coords[:, 1]
        pca_df = pca_df.loc[filtered.index]

        fig, ax = plt.subplots(figsize=(6.6, 4.5), dpi=120)
        style_axes(ax, fig)
        for cname in sorted(pca_df["Cluster_Name"].unique()):
            sub = pca_df[pca_df["Cluster_Name"] == cname]
            ax.scatter(
                sub["PC1"],
                sub["PC2"],
                label=f"{cname} (n={len(sub)})",
                color=palette_map.get(cname, "#64748B"),
                alpha=0.82,
                s=36,
                edgecolors=t["plot_fig"],
                linewidth=0.45,
            )
        ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]*100:.1f}% variansi)", fontweight="bold")
        ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]*100:.1f}% variansi)", fontweight="bold")
        ax.legend(facecolor=t["plot_fig"], edgecolor=t["plot_grid"], labelcolor=t["plot_text"], fontsize=7.8)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with c2:
        st.subheader("Sebaran Kuat Tekan (MPa) per Cluster")
        order = (
            filtered.groupby("Cluster_Name")["Compressive_Strength"]
            .median()
            .sort_values(ascending=False)
            .index.tolist()
        )
        fig2, ax2 = plt.subplots(figsize=(5.8, 4.5), dpi=120)
        style_axes(ax2, fig2)
        sns.boxplot(
            data=filtered,
            y="Cluster_Name",
            x="Compressive_Strength",
            order=order,
            palette=palette_map,
            hue="Cluster_Name",
            legend=False,
            ax=ax2,
            width=0.55,
            fliersize=3,
        )
        ax2.set_xlabel("Kuat Tekan Beton (MPa)", fontweight="bold")
        ax2.set_ylabel("")
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)

with tab2:
    col_a, col_b = st.columns(2, gap="medium")

    with col_a:
        st.subheader("Rasio Air/Semen (W/C) vs Kuat Tekan")
        fig3, ax3 = plt.subplots(figsize=(6.2, 4.3), dpi=120)
        style_axes(ax3, fig3)
        for cname in sorted(filtered["Cluster_Name"].unique()):
            sub = filtered[filtered["Cluster_Name"] == cname]
            ax3.scatter(
                sub["WC_Ratio"],
                sub["Compressive_Strength"],
                label=cname,
                color=palette_map.get(cname, "#64748B"),
                alpha=0.78,
                s=34,
                edgecolors=t["plot_fig"],
                linewidth=0.4,
            )
        ax3.set_xlabel("Rasio Air / Semen (W/C Ratio)", fontweight="bold")
        ax3.set_ylabel("Kuat Tekan (MPa)", fontweight="bold")
        ax3.legend(facecolor=t["plot_fig"], edgecolor=t["plot_grid"], labelcolor=t["plot_text"], fontsize=7.8)
        plt.tight_layout()
        st.pyplot(fig3)
        plt.close(fig3)

    with col_b:
        sel_feat = st.selectbox("Pilih Komponen untuk Profil Rata-Rata per Cluster", FEATURES, index=0)
        mean_by_cluster = filtered.groupby("Cluster_Name")[sel_feat].mean().sort_values(ascending=True)
        colors_bar = [palette_map.get(c, "#64748B") for c in mean_by_cluster.index]
        fig4, ax4 = plt.subplots(figsize=(6.2, 3.65), dpi=120)
        style_axes(ax4, fig4)
        bars = ax4.barh(mean_by_cluster.index, mean_by_cluster.values, color=colors_bar, height=0.56)
        max_v = max(mean_by_cluster.values) if len(mean_by_cluster) else 1
        for bar in bars:
            w = bar.get_width()
            ax4.text(w + max_v * 0.015, bar.get_y() + bar.get_height() / 2, f"{w:.1f}", va="center", fontsize=8.5, fontweight="bold", color=t["plot_text"])
        ax4.set_xlabel(f"Rata-Rata {sel_feat}", fontweight="bold")
        plt.tight_layout()
        st.pyplot(fig4)
        plt.close(fig4)

with tab3:
    st.subheader("Matriks Korelasi 9 Variabel Beton")
    short_labels = {
        "Cement": "Cement",
        "Blast_Furnace_Slag": "Slag",
        "Fly_Ash": "Fly Ash",
        "Water": "Water",
        "Superplasticizer": "Superplast.",
        "Coarse_Aggregate": "Coarse Agg.",
        "Fine_Aggregate": "Fine Agg.",
        "Age": "Age",
        "Compressive_Strength": "Strength (MPa)",
    }
    corr_df = filtered[FEATURES + ["Compressive_Strength"]].rename(columns=short_labels).corr()
    fig5, ax5 = plt.subplots(figsize=(8.4, 5.0), dpi=120)
    fig5.patch.set_facecolor(t["plot_fig"])
    sns.heatmap(
        corr_df,
        annot=True,
        fmt=".2f",
        cmap=t["plot_cmap"],
        center=0,
        linewidths=0.5,
        linecolor=t["plot_fig"],
        annot_kws={"size": 8},
        ax=ax5,
    )
    ax5.set_xticklabels(ax5.get_xticklabels(), rotation=32, ha="right", color=t["plot_text"], fontsize=8.5)
    ax5.set_yticklabels(ax5.get_yticklabels(), rotation=0, color=t["plot_text"], fontsize=8.5)
    cbar = ax5.collections[0].colorbar
    cbar.ax.tick_params(colors=t["plot_text"], labelsize=8)
    plt.tight_layout()
    st.pyplot(fig5)
    plt.close(fig5)

    st.subheader("Sampel Data Terfilter")
    st.dataframe(filtered.head(25), use_container_width=True, hide_index=True)
    with st.expander("Lihat Statistik Deskriptif Lengkap"):
        st.dataframe(filtered[FEATURES + ["Compressive_Strength"]].describe().T.round(2), use_container_width=True)
