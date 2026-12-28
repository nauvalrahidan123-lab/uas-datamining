"""Sistem Desain 2026 MONOLITH: Expressive Minimalism, Tactile Bento Grid, Neo-Serif + Mono, Dual Mode."""
from __future__ import annotations

import streamlit as st


def get_theme_tokens(mode: str = "Warm Mineral (Light)") -> dict[str, str]:
    if mode == "Obsidian Lab (Dark)":
        return {
            "is_dark": "1",
            "bg_canvas": "#0B0F17",
            "bg_grid_dot": "rgba(148, 163, 184, 0.09)",
            "bg_surface": "#121826",
            "bg_surface_alt": "#182132",
            "bg_sidebar": "#0E1420",
            "border_hairline": "rgba(148, 163, 184, 0.22)",
            "border_strong": "rgba(245, 158, 11, 0.45)",
            "text_main": "#F8FAFC",
            "text_muted": "#94A3B8",
            "accent": "#F59E0B",
            "accent_2": "#38BDF8",
            "accent_soft": "rgba(245, 158, 11, 0.14)",
            "accent_text": "#FDE68A",
            "btn_fg": "#0B0F17",
            "header_bg": "rgba(11, 15, 23, 0.84)",
            "plot_fig": "#121826",
            "plot_ax": "#0D131F",
            "plot_text": "#E2E8F0",
            "plot_grid": "#334155",
            "plot_cmap": "coolwarm",
        }
    return {
        "is_dark": "0",
        "bg_canvas": "#F4F2EE",
        "bg_grid_dot": "rgba(20, 20, 19, 0.055)",
        "bg_surface": "#FFFFFF",
        "bg_surface_alt": "#ECE8E1",
        "bg_sidebar": "#EAE6DF",
        "border_hairline": "#DCD6CB",
        "border_strong": "#B45309",
        "text_main": "#141413",
        "text_muted": "#57534E",
        "accent": "#B45309",
        "accent_2": "#0F766E",
        "accent_soft": "#FEF3C7",
        "accent_text": "#92400E",
        "btn_fg": "#FFFFFF",
        "header_bg": "rgba(244, 242, 238, 0.86)",
        "plot_fig": "#FFFFFF",
        "plot_ax": "#FAF9F6",
        "plot_text": "#1C1917",
        "plot_grid": "#CBD5E1",
        "plot_cmap": "RdYlBu_r",
    }


def inject_theme(mode: str = "Warm Mineral (Light)") -> dict[str, str]:
    t = get_theme_tokens(mode)
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

        :root {{
            --bg-canvas: {t['bg_canvas']};
            --bg-surface: {t['bg_surface']};
            --bg-surface-alt: {t['bg_surface_alt']};
            --border-hairline: {t['border_hairline']};
            --text-main: {t['text_main']};
            --text-muted: {t['text_muted']};
            --accent: {t['accent']};
            --accent-2: {t['accent_2']};
        }}

        /* Subtle 2026 architectural dot-grid canvas */
        html, body, [class*="css"], .stApp {{
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: {t['bg_canvas']} !important;
            background-image: radial-gradient({t['bg_grid_dot']} 1px, transparent 1px) !important;
            background-size: 22px 22px !important;
            color: {t['text_main']} !important;
        }}

        /* Translucent header & safe top clearance for Streamlit Cloud toolbar */
        header[data-testid="stHeader"] {{
            background: {t['header_bg']} !important;
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
        }}

        .block-container {{
            max-width: 1240px !important;
            padding-top: 4.2rem !important;
            padding-bottom: 3.2rem !important;
        }}

        /* Sidebar */
        section[data-testid="stSidebar"] {{
            background-color: {t['bg_sidebar']} !important;
            border-right: 1px solid {t['border_hairline']} !important;
        }}
        section[data-testid="stSidebar"] * {{
            color: {t['text_main']} !important;
        }}
        section[data-testid="stSidebar"] a[aria-current="page"] {{
            background-color: {t['bg_surface']} !important;
            border: 1px solid {t['border_hairline']} !important;
            border-left: 3px solid {t['accent']} !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
        }}

        /* 2026 Typography: Neo-Serif Display + Monospace Utility */
        .display-serif {{
            font-family: 'Instrument Serif', Georgia, serif !important;
            font-size: 2.75rem;
            font-weight: 400;
            line-height: 1.08;
            letter-spacing: -0.015em;
            color: {t['text_main']} !important;
            margin: 0.25rem 0 0.7rem 0;
        }}
        .mono-kicker {{
            font-family: 'JetBrains Mono', monospace !important;
            font-size: 0.73rem;
            font-weight: 600;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: {t['accent']} !important;
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
        }}
        .mono-pill {{
            font-family: 'JetBrains Mono', monospace !important;
            font-size: 0.72rem;
            font-weight: 600;
            padding: 0.24rem 0.72rem;
            border-radius: 999px;
            background: {t['accent_soft']};
            color: {t['accent_text']} !important;
            border: 1px solid {t['border_strong']};
            display: inline-block;
            margin-bottom: 0.55rem;
        }}

        /* 2026 Tactile Bento Card (1px architectural hairline, subtle hover lift) */
        .bento-card {{
            background: {t['bg_surface']};
            border: 1px solid {t['border_hairline']};
            border-radius: 16px;
            padding: 1.45rem 1.6rem;
            margin-bottom: 1rem;
            transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.22s ease;
        }}
        .bento-card:hover {{
            border-color: {t['border_strong']};
            transform: translateY(-2px);
        }}
        .bento-card h3, .bento-card h4 {{
            color: {t['text_main']} !important;
            margin-top: 0.15rem;
            margin-bottom: 0.6rem;
            font-weight: 700;
        }}
        .bento-card p, .bento-card li {{
            color: {t['text_muted']} !important;
            font-size: 0.94rem;
            line-height: 1.65;
        }}

        /* Spec Telemetry List inside Bento */
        .spec-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.58rem 0;
            border-bottom: 1px solid {t['border_hairline']};
            font-size: 0.88rem;
        }}
        .spec-row:last-child {{
            border-bottom: none;
        }}
        .spec-key {{
            color: {t['text_muted']} !important;
        }}
        .spec-val {{
            font-family: 'JetBrains Mono', monospace !important;
            font-weight: 600;
            color: {t['text_main']} !important;
        }}

        /* Streamlit Metrics styled as Bento KPI Tiles */
        div[data-testid="stMetric"] {{
            background: {t['bg_surface']} !important;
            border: 1px solid {t['border_hairline']} !important;
            border-radius: 14px !important;
            padding: 1rem 1.2rem !important;
            transition: border-color 0.2s ease, transform 0.2s ease;
        }}
        div[data-testid="stMetric"]:hover {{
            border-color: {t['border_strong']} !important;
            transform: translateY(-2px);
        }}
        div[data-testid="stMetricLabel"] {{
            font-family: 'JetBrains Mono', monospace !important;
            color: {t['text_muted']} !important;
            font-size: 0.76rem !important;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        div[data-testid="stMetricValue"] {{
            font-family: 'JetBrains Mono', monospace !important;
            color: {t['text_main']} !important;
            font-weight: 700 !important;
            font-size: 1.55rem !important;
        }}

        /* Form inputs & dark/light self-contained contrast */
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div,
        .stNumberInput input,
        .stTextInput input {{
            background-color: {t['bg_surface']} !important;
            color: {t['text_main']} !important;
            border-color: {t['border_hairline']} !important;
            border-radius: 10px !important;
        }}
        label, .stMarkdown p, .stCaption {{
            color: {t['text_muted']} !important;
        }}
        h1, h2, h3, h4 {{
            color: {t['text_main']} !important;
        }}

        /* Inline code */
        code {{
            font-family: 'JetBrains Mono', monospace !important;
            background: {t['accent_soft']} !important;
            color: {t['accent_text']} !important;
            padding: 0.12rem 0.38rem !important;
            border-radius: 6px !important;
            font-size: 0.84em !important;
        }}

        /* Tactile Buttons */
        .stButton > button {{
            background: {t['bg_surface']} !important;
            color: {t['text_main']} !important;
            border: 1px solid {t['border_hairline']} !important;
            border-radius: 999px !important;
            font-weight: 600 !important;
            font-size: 0.84rem !important;
            transition: all 0.18s ease !important;
        }}
        .stButton > button:hover {{
            border-color: {t['accent']} !important;
            color: {t['accent']} !important;
            transform: translateY(-1px);
        }}
        .stFormSubmitButton > button {{
            background: {t['accent']} !important;
            color: {t['btn_fg']} !important;
            border: none !important;
            border-radius: 12px !important;
            font-weight: 700 !important;
            padding: 0.62rem 1.3rem !important;
            letter-spacing: 0.01em;
        }}
        .stFormSubmitButton > button:hover {{
            filter: brightness(1.08);
            transform: translateY(-1px);
        }}

        /* Tabs */
        button[data-baseweb="tab"] {{
            font-weight: 600 !important;
            color: {t['text_muted']} !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            color: {t['accent']} !important;
            border-bottom-color: {t['accent']} !important;
        }}

        /* Expander */
        details[data-testid="stExpander"] {{
            background: {t['bg_surface']} !important;
            border: 1px solid {t['border_hairline']} !important;
            border-radius: 14px !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    return t
