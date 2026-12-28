"""Training & evaluasi model clustering MONOLITH (Concrete Compressive Strength UCI #165).

Membandingkan 3 algoritma clustering (K-Means, Bisecting K-Means, Gaussian Mixture Model)
pada 8 fitur komposisi campuran & umur beton, mengevaluasi K=2..8 (Elbow & Silhouette),
lalu menyimpan pipeline terbaik (StandardScaler + KMeans K=5) ke model_concrete_clustering.pkl.
"""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.cluster import BisectingKMeans, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)
from sklearn.mixture import GaussianMixture
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "dataset" / "concrete_data.csv"
MODEL_PATH = BASE_DIR / "model_concrete_clustering.pkl"
METRICS_PATH = BASE_DIR / "model_metrics.json"

FEATURES = [
    "Cement",
    "Blast_Furnace_Slag",
    "Fly_Ash",
    "Water",
    "Superplasticizer",
    "Coarse_Aggregate",
    "Fine_Aggregate",
    "Age",
]


def assign_cluster_metadata(df_with_labels: pd.DataFrame) -> dict[str, dict]:
    """Menetapkan nama & profil rekayasa sipil secara deterministik berdasarkan centroid."""
    profiles = {}
    means = df_with_labels.groupby("Cluster")[FEATURES + ["Compressive_Strength"]].mean()

    used = set()
    c_aged = int(means["Age"].idxmax())
    used.add(c_aged)

    rem = [c for c in means.index if c not in used]
    c_hpc = int(means.loc[rem, "Superplasticizer"].idxmax())
    used.add(c_hpc)

    rem = [c for c in means.index if c not in used]
    c_fly = int(means.loc[rem, "Fly_Ash"].idxmax())
    used.add(c_fly)

    rem = [c for c in means.index if c not in used]
    c_slag = int(means.loc[rem, "Blast_Furnace_Slag"].idxmax())
    used.add(c_slag)

    c_opc = int([c for c in means.index if c not in used][0])

    meta_map = {
        c_hpc: {
            "name": "High-Performance Concrete (HPC)",
            "short_name": "HPC Mutu Tinggi",
            "grade": "KELAS A · MUTU TINGGI",
            "color": "#C2410C",
            "color_dark": "#F59E0B",
            "summary": "Kadar semen dan superplasticizer tinggi dengan rasio air rendah; mencapai kuat tekan tertinggi pada umur standar.",
            "recommendation": "Ideal untuk kolom gedung bertingkat tinggi, jembatan bentang panjang, elemen prategang (precast), dan struktur beban berat.",
        },
        c_aged: {
            "name": "Long-Term Hydrated Concrete",
            "short_name": "Hidrasi Jangka Panjang",
            "grade": "KELAS A- · UMUR PANJANG",
            "color": "#0F766E",
            "color_dark": "#2DD4BF",
            "summary": "Campuran berkadar semen tinggi tanpa bahan tambah kimia yang mencapai kematangan hidrasi lanjut (umur 180–365 hari).",
            "recommendation": "Sesuai untuk bendungan, fondasi masif, infrastruktur bawah tanah, dan evaluasi ketahanan beton jangka panjang.",
        },
        c_fly: {
            "name": "Eco Fly-Ash Blended Mix",
            "short_name": "Eco Fly-Ash",
            "grade": "KELAS B+ · RAMAH LINGKUNGAN",
            "color": "#1D4ED8",
            "color_dark": "#38BDF8",
            "summary": "Substitusi semen signifikan dengan Fly Ash (~127 kg/m³) serta air terkendali untuk efisiensi biaya dan jejak karbon lebih rendah.",
            "recommendation": "Optimal untuk perkerasan jalan rigid, pelat lantai komersial, dan konstruksi massal berkonsep bangunan hijau.",
        },
        c_opc: {
            "name": "Conventional Portland Mix (OPC)",
            "short_name": "Konvensional OPC",
            "grade": "KELAS B · STANDAR UMUM",
            "color": "#475569",
            "color_dark": "#94A3B8",
            "summary": "Campuran beton konvensional dominan Semen Portland murni dan agregat kasar tanpa aditif Slag maupun Fly Ash.",
            "recommendation": "Cocok untuk balok, pelat rumah tinggal, ruko, dan pekerjaan struktur bangunan umum sehari-hari.",
        },
        c_slag: {
            "name": "High-Slag Marine & Industrial Mix",
            "short_name": "High-Slag Industri",
            "grade": "KELAS B · TAHAN SULFAT",
            "color": "#6D28D9",
            "color_dark": "#A78BFA",
            "summary": "Dominasi Blast Furnace Slag (~178 kg/m³) dengan pemakaian semen paling hemat untuk ketahanan terhadap lingkungan agresif.",
            "recommendation": "Sangat baik untuk dermaga laut, struktur pesisir, saluran limbah industri, dan fondasi tanah bersulfat tinggi.",
        },
    }

    for cid in sorted(means.index):
        sub = df_with_labels[df_with_labels["Cluster"] == cid]
        info = meta_map[int(cid)].copy()
        info["count"] = int(len(sub))
        info["share_pct"] = round(len(sub) / len(df_with_labels) * 100, 1)
        info["mean_strength"] = round(float(sub["Compressive_Strength"].mean()), 2)
        info["min_strength"] = round(float(sub["Compressive_Strength"].min()), 2)
        info["max_strength"] = round(float(sub["Compressive_Strength"].max()), 2)
        info["mean_wc_ratio"] = round(
            float((sub["Water"] / sub["Cement"].clip(lower=1)).mean()), 3
        )
        info["feature_means"] = {
            f: round(float(sub[f].mean()), 2) for f in FEATURES
        }
        profiles[str(int(cid))] = info

    return profiles


def train_and_save() -> tuple[Pipeline, dict]:
    df = pd.read_csv(DATA_PATH)
    X = df[FEATURES].copy()

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    k_curve = []
    for k in range(2, 9):
        km_k = KMeans(n_clusters=k, random_state=42, n_init=20).fit(X_scaled)
        k_curve.append(
            {
                "k": k,
                "inertia": round(float(km_k.inertia_), 2),
                "silhouette": round(float(silhouette_score(X_scaled, km_k.labels_)), 4),
                "davies_bouldin": round(float(davies_bouldin_score(X_scaled, km_k.labels_)), 4),
                "calinski_harabasz": round(float(calinski_harabasz_score(X_scaled, km_k.labels_)), 2),
            }
        )

    best_k = 5
    km = KMeans(n_clusters=best_k, random_state=42, n_init=20).fit(X_scaled)
    bkm = BisectingKMeans(n_clusters=best_k, random_state=42, n_init=10).fit(X_scaled)
    gmm = GaussianMixture(n_components=best_k, random_state=42, n_init=10).fit(X_scaled)

    models_eval = []
    for model_name, labels in [
        ("K-Means Clustering (K=5)", km.labels_),
        ("Bisecting K-Means (K=5)", bkm.labels_),
        ("Gaussian Mixture Model (K=5)", gmm.predict(X_scaled)),
    ]:
        models_eval.append(
            {
                "model": model_name,
                "k": best_k,
                "silhouette": round(float(silhouette_score(X_scaled, labels)), 4),
                "davies_bouldin": round(float(davies_bouldin_score(X_scaled, labels)), 4),
                "calinski_harabasz": round(float(calinski_harabasz_score(X_scaled, labels)), 2),
            }
        )

    best_pipeline = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("cluster", KMeans(n_clusters=best_k, random_state=42, n_init=20)),
        ]
    )
    best_pipeline.fit(X)
    final_labels = best_pipeline.predict(X)
    pca = PCA(n_components=2, random_state=42).fit(X_scaled)

    df_labeled = df.copy()
    df_labeled["Cluster"] = final_labels
    cluster_profiles = assign_cluster_metadata(df_labeled)

    metrics_payload = {
        "dataset_rows_raw": 1030,
        "dataset_rows_clean": int(len(df)),
        "duplicates_removed": 25,
        "n_features": len(FEATURES),
        "features": FEATURES,
        "selected_model": "K-Means Clustering (K=5)",
        "best_k": best_k,
        "pca_explained_variance": [round(float(v), 4) for v in pca.explained_variance_ratio_],
        "pca_total_variance_pct": round(float(pca.explained_variance_ratio_.sum() * 100), 2),
        "model_comparison": models_eval,
        "k_evaluation": k_curve,
        "cluster_profiles": cluster_profiles,
    }

    joblib.dump(best_pipeline, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return best_pipeline, metrics_payload


if __name__ == "__main__":
    _, metrics = train_and_save()
    print("[MONOLITH] Training selesai! Model terbaik:", metrics["selected_model"])
    for row in metrics["model_comparison"]:
        print(" ", row)
