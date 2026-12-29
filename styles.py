"""
styles.py - Tema visual tambahan untuk UTM ParcelHub.
Semua penggayaan diuruskan dari Python supaya app.py kekal ringkas
dan senang diterangkan semasa presentation.
"""

import base64
from pathlib import Path

import streamlit as st

ASSETS_DIR = Path(__file__).parent / "assets"


def _img_data_uri(filename):
    """Tukar fail gambar tempatan kepada data URI untuk latar banner."""
    path = ASSETS_DIR / filename
    if not path.exists():
        return ""
    mime = "image/jpeg" if path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def apply_custom_theme(active_nav_key=""):
    """Suntik gaya visual lembut (kad putih, bayang halus, warna pastel)."""
    banner_uri = _img_data_uri("header_banner.jpg")
    banner_bg = (
        f"url('{banner_uri}') right center / cover no-repeat, #F9F3F5"
        if banner_uri
        else "linear-gradient(110deg, #FBF6F8 60%, #7A0F30 60% 66%, #EAD8DF 66%)"
    )

    active_selector = (
        f'.st-key-{active_nav_key} button' if active_nav_key else '.st-key-__none__'
    )

    css = f"""
    <style>
    /* Susun ruang halaman utama supaya padat & kemas */
    .block-container {{
        max-width: 1380px !important;
        padding-top: 1.4rem !important;
        padding-bottom: 2rem !important;
        padding-left: 1.8rem !important;
        padding-right: 1.8rem !important;
    }}
    header[data-testid="stHeader"] {{
        background: transparent !important;
    }}
    #MainMenu, footer {{
        visibility: hidden;
    }}

    /* Sidebar UTM Maroon yang kemas */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #750F2F 0%, #6D0E2B 58%, #580921 100%) !important;
        box-shadow: 4px 0 18px rgba(74, 10, 30, 0.14);
    }}
    section[data-testid="stSidebar"] > div:first-child {{
        padding-top: 1.1rem !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {{
        color: #FFFFFF !important;
        margin-bottom: 0.1rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.01em;
    }}
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
        color: rgba(255, 255, 255, 0.80) !important;
        font-size: 0.82rem !important;
    }}

    /* Butang navigasi sidebar tanpa kotak */
    section[data-testid="stSidebar"] [class*="st-key-nav_"] button {{
        width: 100% !important;
        justify-content: flex-start !important;
        text-align: left !important;
        background: transparent !important;
        border: none !important;
        color: rgba(255, 255, 255, 0.90) !important;
        font-weight: 500 !important;
        font-size: 0.94rem !important;
        padding: 0.58rem 0.9rem !important;
        border-radius: 10px !important;
        box-shadow: none !important;
        transition: all 0.16s ease;
    }}
    section[data-testid="stSidebar"] [class*="st-key-nav_"] button:hover {{
        background: rgba(255, 255, 255, 0.12) !important;
        color: #FFFFFF !important;
        transform: translateX(2px);
    }}
    {active_selector} {{
        background: #9E3B58 !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 12px rgba(40, 4, 15, 0.25) !important;
    }}

    /* Banner sambutan atas dengan gambar kampus */
    .st-key-welcome_banner {{
        background: {banner_bg} !important;
        border: 1px solid #EADCE1 !important;
        border-radius: 16px !important;
        padding: 1.35rem 1.8rem !important;
        box-shadow: 0 6px 20px rgba(109, 14, 43, 0.08) !important;
        margin-bottom: 0.9rem !important;
        min-height: 122px;
    }}
    .welcome-title {{
        font-size: 1.95rem;
        font-weight: 800;
        color: #24131A;
        margin: 0;
        line-height: 1.2;
        letter-spacing: -0.02em;
    }}
    .welcome-sub {{
        font-size: 0.96rem;
        color: #544149;
        margin: 0.32rem 0 0 0;
    }}

    /* Pill tarikh & menu admin di bucu kanan banner */
    .top-pill {{
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: rgba(255, 255, 255, 0.94);
        border: 1px solid #E5D7DC;
        border-radius: 999px;
        padding: 0.38rem 0.85rem;
        font-size: 0.82rem;
        font-weight: 600;
        color: #3A252D;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
        white-space: nowrap;
    }}
    [class*="st-key-admin_menu_pop"] button {{
        background: rgba(255, 255, 255, 0.96) !important;
        border: 1px solid #E5D7DC !important;
        border-radius: 999px !important;
        color: #24131A !important;
        font-weight: 700 !important;
        font-size: 0.84rem !important;
        padding: 0.32rem 0.85rem !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05) !important;
    }}

    /* Kad putih lembut dengan bayang profesional */
    .white-card,
    [class*="st-key-card_"] {{
        background: #FFFFFF !important;
        border: 1px solid #ECE0E5 !important;
        border-radius: 16px !important;
        padding: 1.15rem 1.25rem !important;
        box-shadow: 0 4px 16px rgba(109, 14, 43, 0.06) !important;
    }}
    [class*="st-key-recent_card"] {{
        background: #FFFFFF !important;
        border: 1px solid #ECE0E5 !important;
        border-radius: 16px !important;
        padding: 0 0 0.85rem 0 !important;
        box-shadow: 0 4px 16px rgba(109, 14, 43, 0.06) !important;
        overflow: hidden !important;
    }}
    .maroon-card-header {{
        background: linear-gradient(90deg, #7A0F30 0%, #961A3F 100%);
        color: #FFFFFF;
        font-weight: 700;
        font-size: 1rem;
        padding: 0.72rem 1.15rem;
        margin: -1px -1px 0.65rem -1px;
        border-radius: 15px 15px 0 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }}
    .card-title-row {{
        display: flex;
        align-items: center;
        gap: 0.45rem;
        font-size: 1rem;
        font-weight: 700;
        color: #24131A;
        margin-bottom: 0.4rem;
    }}
    .card-title-icon {{
        color: #7A0F30;
        font-size: 1.05rem;
    }}

    /* Kad KPI berwarna seperti rujukan */
    .kpi-card {{
        background: #FFFFFF;
        border: 1px solid #ECE0E5;
        border-radius: 14px;
        padding: 0.95rem 1rem;
        box-shadow: 0 4px 14px rgba(109, 14, 43, 0.06);
        display: flex;
        align-items: center;
        gap: 0.85rem;
        min-height: 92px;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }}
    .kpi-card:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(109, 14, 43, 0.10);
    }}
    .kpi-icon-box {{
        width: 48px;
        height: 48px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.45rem;
        flex-shrink: 0;
    }}
    .kpi-label {{
        font-size: 0.78rem;
        font-weight: 600;
        color: #5C4951;
        margin: 0;
        line-height: 1.25;
    }}
    .kpi-value-row {{
        display: flex;
        align-items: baseline;
        gap: 0.45rem;
        margin-top: 0.15rem;
    }}
    .kpi-value {{
        font-size: 1.65rem;
        font-weight: 800;
        color: #1F1117;
        line-height: 1.1;
    }}
    .kpi-trend-up {{
        font-size: 0.72rem;
        font-weight: 700;
        color: #2E8B3D;
        background: #E8F6EB;
        padding: 0.1rem 0.42rem;
        border-radius: 999px;
    }}
    .kpi-trend-down {{
        font-size: 0.72rem;
        font-weight: 700;
        color: #C62828;
        background: #FCEAEA;
        padding: 0.1rem 0.42rem;
        border-radius: 999px;
    }}

    /* Legenda carta donut */
    .donut-legend-row {{
        display: flex;
        align-items: center;
        gap: 0.55rem;
        padding: 0.34rem 0.25rem;
        font-size: 0.87rem;
        color: #311F26;
        border-bottom: 1px dashed #F1E8EC;
    }}
    .donut-legend-row:last-child {{
        border-bottom: none;
    }}
    .donut-dot {{
        width: 11px;
        height: 11px;
        border-radius: 50%;
        flex-shrink: 0;
    }}
    .donut-pct {{
        margin-left: auto;
        font-weight: 700;
        color: #24131A;
    }}

    /* Jadual aktiviti terkini (header + pill status) */
    .act-hdr {{
        font-size: 0.78rem;
        font-weight: 700;
        color: #5C4951;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        padding: 0.2rem 0 0.35rem 0;
        border-bottom: 1px solid #EFE4E8;
    }}
    .act-cell {{
        font-size: 0.86rem;
        color: #2B1A20;
        padding: 0.35rem 0;
    }}
    .status-pill {{
        display: inline-block;
        padding: 0.2rem 0.62rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        white-space: nowrap;
    }}
    [class*="st-key-view_btn_"] button {{
        background: #7A0F30 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.26rem 0.75rem !important;
        font-size: 0.78rem !important;
        font-weight: 600 !important;
        min-height: 1.95rem !important;
        line-height: 1.2 !important;
    }}
    [class*="st-key-view_btn_"] button:hover {{
        background: #9B1840 !important;
    }}

    /* Kad Quick Actions pastel 2x2 */
    [class*="st-key-qa_"] button {{
        width: 100% !important;
        min-height: 82px !important;
        border-radius: 14px !important;
        border: 1px solid rgba(109, 14, 43, 0.08) !important;
        padding: 0.8rem 1rem !important;
        text-align: left !important;
        justify-content: flex-start !important;
        white-space: pre-line !important;
        color: #24131A !important;
        font-weight: 700 !important;
        font-size: 0.90rem !important;
        line-height: 1.35 !important;
        box-shadow: 0 3px 10px rgba(109, 14, 43, 0.05) !important;
        transition: transform 0.14s ease, box-shadow 0.14s ease !important;
    }}
    [class*="st-key-qa_"] button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 7px 16px rgba(109, 14, 43, 0.10) !important;
    }}
    .st-key-qa_track button {{
        background: linear-gradient(135deg, #FDE2E9 0%, #FAD1DC 100%) !important;
    }}
    .st-key-qa_book button {{
        background: linear-gradient(135deg, #FFF1DC 0%, #FDE3BC 100%) !important;
    }}
    .st-key-qa_qr button {{
        background: linear-gradient(135deg, #F1E5FC 0%, #E5D1F8 100%) !important;
    }}
    .st-key-qa_report button {{
        background: linear-gradient(135deg, #E2F5E8 0%, #CDECD7 100%) !important;
    }}

    /* Tagline bawah sidebar */
    .sidebar-tagline {{
        text-align: center;
        color: rgba(255, 240, 244, 0.92);
        font-style: italic;
        font-size: 0.92rem;
        font-weight: 500;
        margin-top: -0.3rem;
        line-height: 1.35;
    }}
    </style>
    """
    st.html(css)
