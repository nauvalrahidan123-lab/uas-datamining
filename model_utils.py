"""Utilitas dataset & Auto-Verify/Auto-Heal Model Loader untuk MONOLITH."""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from train_model import FEATURES, METRICS_PATH, MODEL_PATH, train_and_save

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "dataset" / "concrete_data.csv"


@st.cache_data
def load_dataset() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


@st.cache_resource
def load_clustering_artifacts():
    """Memuat model .pkl dengan verifikasi otomatis; auto-heal <1 detik bila beda versi sklearn/numpy."""
    df = load_dataset()
    sample_X = df[FEATURES].iloc[:3]

    need_retrain = not MODEL_PATH.exists() or not METRICS_PATH.exists()
    pipeline = None
    metrics = None

    if not need_retrain:
        try:
            pipeline = joblib.load(MODEL_PATH)
            _ = pipeline.predict(sample_X)
            metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
        except Exception:
            need_retrain = True

    if need_retrain:
        pipeline, metrics = train_and_save()

    return pipeline, metrics


@st.cache_data
def load_clustered_dataset() -> pd.DataFrame:
    df = load_dataset().copy()
    pipeline, metrics = load_clustering_artifacts()
    df["Cluster"] = pipeline.predict(df[FEATURES])
    profiles = metrics["cluster_profiles"]
    df["Cluster_Name"] = df["Cluster"].astype(str).map(
        lambda c: profiles[c]["short_name"]
    )
    df["WC_Ratio"] = (df["Water"] / df["Cement"].clip(lower=1)).round(3)
    return df
