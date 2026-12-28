import streamlit as st
from theme import inject_theme

st.set_page_config(
    page_title="MONOLITH — Concrete Mix Clustering Intelligence",
    page_icon="◼️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.session_state.setdefault("ui_theme_mode", "Warm Mineral (Light)")

with st.sidebar:
    st.markdown("### ◼️ MONOLITH")
    st.caption("Concrete Mix Clustering · UCI #165")
    theme_mode = st.radio(
        "Mode Tampilan (2026 UI)",
        ["Warm Mineral (Light)", "Obsidian Lab (Dark)"],
        key="ui_theme_mode",
        horizontal=False,
    )
    st.markdown("---")

tokens = inject_theme(theme_mode)
st.session_state["theme_tokens"] = tokens

pages = [
    st.Page("halaman_utama.py", title="Beranda Bento", icon="🏛️", default=True),
    st.Page("hal_1.py", title="Eksplorasi Data (EDA)", icon="📊"),
    st.Page("hal_2.py", title="Simulasi Cluster Beton", icon="🧪"),
    st.Page("hal_3.py", title="Evaluasi & Model", icon="📐"),
]

pg = st.navigation(pages)

with st.sidebar:
    st.markdown(
        """
        **Pendekatan:** Unsupervised Clustering  
        **Model Final:** `K-Means (K = 5)`  
        **Dataset:** 1.005 formulasi unik  
        **Validasi:** Silhouette · DBI · CHI
        """
    )

pg.run()
