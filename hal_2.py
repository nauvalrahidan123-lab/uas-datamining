import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from model_utils import load_clustering_artifacts
from theme import get_theme_tokens
from train_model import FEATURES

pipeline, metrics = load_clustering_artifacts()
profiles = metrics["cluster_profiles"]
t = st.session_state.get("theme_tokens") or get_theme_tokens()
is_dark = t["is_dark"] == "1"

PRESETS = {
    "HPC Mutu Tinggi": {
        "Cement": 425.0,
        "Blast_Furnace_Slag": 106.0,
        "Fly_Ash": 0.0,
        "Water": 153.5,
        "Superplasticizer": 16.5,
        "Coarse_Aggregate": 852.1,
        "Fine_Aggregate": 887.1,
        "Age": 28,
    },
    "Eco Fly-Ash": {
        "Cement": 215.0,
        "Blast_Furnace_Slag": 0.0,
        "Fly_Ash": 140.0,
        "Water": 168.0,
        "Superplasticizer": 9.5,
        "Coarse_Aggregate": 1005.0,
        "Fine_Aggregate": 810.0,
        "Age": 28,
    },
    "High-Slag Laut": {
        "Cement": 195.0,
        "Blast_Furnace_Slag": 190.0,
        "Fly_Ash": 20.0,
        "Water": 192.0,
        "Superplasticizer": 3.5,
        "Coarse_Aggregate": 955.0,
        "Fine_Aggregate": 745.0,
        "Age": 28,
    },
    "Konvensional OPC": {
        "Cement": 355.0,
        "Blast_Furnace_Slag": 0.0,
        "Fly_Ash": 0.0,
        "Water": 190.0,
        "Superplasticizer": 0.0,
        "Coarse_Aggregate": 1020.0,
        "Fine_Aggregate": 765.0,
        "Age": 28,
    },
    "Curing 270 Hari": {
        "Cement": 340.0,
        "Blast_Furnace_Slag": 60.0,
        "Fly_Ash": 0.0,
        "Water": 215.0,
        "Superplasticizer": 0.0,
        "Coarse_Aggregate": 965.0,
        "Fine_Aggregate": 685.0,
        "Age": 270,
    },
}

for feat, val in PRESETS["HPC Mutu Tinggi"].items():
    st.session_state.setdefault(f"mn_{feat}", float(val) if feat != "Age" else int(val))

st.markdown('<div class="mono-kicker">LIVE MIX SEGMENTATION ENGINE · SPLIT-SCREEN WORKSPACE</div>', unsafe_allow_html=True)
st.markdown('<h1 class="display-serif" style="font-size:2.3rem;">Simulasi & Prediksi Cluster Campuran Beton</h1>', unsafe_allow_html=True)
st.caption("Pilih preset skenario cepat atau atur 8 komposisi campuran beton di panel kiri untuk mengidentifikasi kelas cluster secara real-time.")

pcols = st.columns(len(PRESETS))
for idx, (pname, pvals) in enumerate(PRESETS.items()):
    if pcols[idx].button(f"⚡ {pname}", use_container_width=True, key=f"mn_preset_{idx}"):
        for feat, val in pvals.items():
            st.session_state[f"mn_{feat}"] = float(val) if feat != "Age" else int(val)

st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

left_form, right_result = st.columns([6.8, 5.2], gap="large")

with left_form:
    with st.form("monolith_cluster_form"):
        tab_bind, tab_agg = st.tabs(["🧪 Material Pengikat & Aditif", "🪨 Agregat & Umur Curing"])

        with tab_bind:
            cement = st.slider("Cement / Semen Portland (kg/m³)", 100.0, 540.0, key="mn_Cement", step=1.0)
            slag = st.slider("Blast Furnace Slag (kg/m³)", 0.0, 360.0, key="mn_Blast_Furnace_Slag", step=1.0)
            fly_ash = st.slider("Fly Ash / Abu Terbang (kg/m³)", 0.0, 205.0, key="mn_Fly_Ash", step=1.0)
            water = st.slider("Water / Air (kg/m³)", 120.0, 250.0, key="mn_Water", step=0.5)
            superplasticizer = st.slider("Superplasticizer (kg/m³)", 0.0, 33.0, key="mn_Superplasticizer", step=0.1)

        with tab_agg:
            coarse_agg = st.slider("Coarse Aggregate / Agregat Kasar (kg/m³)", 800.0, 1150.0, key="mn_Coarse_Aggregate", step=1.0)
            fine_agg = st.slider("Fine Aggregate / Agregat Halus (kg/m³)", 590.0, 1000.0, key="mn_Fine_Aggregate", step=1.0)
            age = st.number_input("Age / Umur Perawatan (Hari)", min_value=1, max_value=365, key="mn_Age", step=1)

        submitted = st.form_submit_button("🔍 Identifikasi Cluster Campuran", use_container_width=True)

current_input = pd.DataFrame(
    [
        {
            "Cement": float(st.session_state["mn_Cement"]),
            "Blast_Furnace_Slag": float(st.session_state["mn_Blast_Furnace_Slag"]),
            "Fly_Ash": float(st.session_state["mn_Fly_Ash"]),
            "Water": float(st.session_state["mn_Water"]),
            "Superplasticizer": float(st.session_state["mn_Superplasticizer"]),
            "Coarse_Aggregate": float(st.session_state["mn_Coarse_Aggregate"]),
            "Fine_Aggregate": float(st.session_state["mn_Fine_Aggregate"]),
            "Age": int(st.session_state["mn_Age"]),
        }
    ]
)

if submitted or "mn_last_input" in st.session_state:
    if submitted:
        st.session_state["mn_last_input"] = current_input.copy()
    active_df = st.session_state["mn_last_input"]

    cid = int(pipeline.predict(active_df)[0])
    dists = pipeline.transform(active_df)[0]
    inv_d = 1.0 / (dists + 1e-6)
    affinity_pct = float(inv_d[cid] / inv_d.sum() * 100)
    prof = profiles[str(cid)]
    accent_c = prof["color_dark"] if is_dark else prof["color"]
    wc = float(active_df["Water"].iloc[0] / max(active_df["Cement"].iloc[0], 1.0))

    with right_result:
        st.markdown(
            f"""
            <div class="bento-card" style="border: 2px solid {accent_c};">
                <div class="mono-kicker" style="color: {accent_c} !important;">
                    CLUSTER {cid} · {prof['grade']}
                </div>
                <h3 style="margin: 0.3rem 0 0.45rem 0; font-size: 1.4rem;">{prof['name']}</h3>
                <p style="margin-bottom: 0.85rem;">{prof['summary']}</p>
                <div class="spec-row">
                    <span class="spec-key">Benchmark Kuat Tekan</span>
                    <span class="spec-val" style="color: {accent_c} !important;">{prof['mean_strength']:.1f} MPa</span>
                </div>
                <div class="spec-row">
                    <span class="spec-key">Rentang Historis Cluster</span>
                    <span class="spec-val">{prof['min_strength']:.1f} – {prof['max_strength']:.1f} MPa</span>
                </div>
                <div class="spec-row">
                    <span class="spec-key">Rasio Air/Semen Input</span>
                    <span class="spec-val">{wc:.3f} (Cluster: {prof['mean_wc_ratio']:.3f})</span>
                </div>
                <div class="spec-row">
                    <span class="spec-key">Jarak ke Centroid</span>
                    <span class="spec-val">{dists[cid]:.3f}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(f"Kedekatan relatif ke Centroid Cluster {cid}: **{affinity_pct:.1f}%**")
        st.progress(min(max(affinity_pct / 100.0, 0.05), 1.0))
        st.success(f"**Rekomendasi Aplikasi:** {prof['recommendation']}")

    # Grafik Jarak ke Semua Centroid
    st.subheader("Profil Jarak Euclidean terhadap Seluruh Centroid Cluster")
    dist_rows = []
    for c_idx, d_val in enumerate(dists):
        p_i = profiles[str(c_idx)]
        dist_rows.append(
            {
                "Segmen": f"C{c_idx}: {p_i['short_name']}",
                "Jarak": float(d_val),
                "Warna": p_i["color_dark"] if is_dark else p_i["color"],
            }
        )
    dist_df = pd.DataFrame(dist_rows).sort_values("Jarak", ascending=True)

    fig, ax = plt.subplots(figsize=(8.4, 3.1), dpi=120)
    fig.patch.set_facecolor(t["plot_fig"])
    ax.set_facecolor(t["plot_ax"])
    bars = ax.barh(dist_df["Segmen"], dist_df["Jarak"], color=dist_df["Warna"], height=0.55)
    ax.invert_yaxis()
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.06, bar.get_y() + bar.get_height() / 2, f"{w:.3f}", va="center", fontsize=8.5, fontweight="bold", color=t["plot_text"])
    ax.set_xlabel("Jarak Euclidean Terstandarisasi (Semakin kecil = semakin mirip)", color=t["plot_text"], fontsize=9, fontweight="bold")
    ax.tick_params(colors=t["plot_text"], labelsize=8.5)
    ax.grid(True, axis="x", linestyle="--", alpha=0.25, color=t["plot_grid"])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color(t["plot_grid"])
    ax.spines["left"].set_color(t["plot_grid"])
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    with st.expander("🔍 Lihat Data Input yang Dikirim ke Model & Perbandingan Rata-Rata Cluster"):
        comp_rows = []
        for f in FEATURES:
            comp_rows.append(
                {
                    "Fitur": f,
                    "Input Anda": round(float(active_df[f].iloc[0]), 2),
                    f"Rata-Rata Cluster {cid}": prof["feature_means"][f],
                }
            )
        st.dataframe(pd.DataFrame(comp_rows), use_container_width=True, hide_index=True)

    st.info(
        "**Disclaimer:** Hasil pengelompokan dan benchmark kuat tekan historis (MPa) bersifat estimasi "
        "berbasis dataset laboratorium UCI Concrete Compressive Strength (Prof. I-Cheng Yeh). "
        "Untuk penerapan konstruksi aktual, tetap wajib dilakukan pengujian kuat tekan benda uji sesuai standar SNI/ASTM."
    )
else:
    with right_result:
        st.markdown(
            """
            <div class="bento-card">
                <div class="mono-kicker">● MENUNGGU SIMULASI</div>
                <h4>Siap Mengidentifikasi Segmen Campuran</h4>
                <p>
                    Pilih salah satu preset cepat di atas atau sesuaikan 8 parameter campuran pada
                    panel kiri, lalu tekan tombol <b>🔍 Identifikasi Cluster Campuran</b> untuk melihat
                    segmen cluster, benchmark kuat tekan historis, jarak ke seluruh centroid, dan
                    rekomendasi teknisnya.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
