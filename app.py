"""app.py — Antarmuka Sistem Administrasi Transaksi ULTRA LAUNDRY.

Aplikasi Streamlit (layout wide) dengan 4 menu navigasi:

    1. Beranda            — ringkasan omzet, jumlah nota, dan grafik
    2. Data Pelanggan    — CRUD pelanggan + penelusuran riwayat transaksinya
    3. Kategori & Layanan — CRUD kategori dan layanan (harga satuan)
    4. Kasir             — keranjang (session_state) -> simpan nota

Seluruh perhitungan total dilakukan secara dinamis dari tabel
``detail_transaksi``; tidak ada kolom total yang disimpan di database.
"""

from __future__ import annotations

import base64
import sqlite3
from datetime import date, timedelta
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

import database
import keamanan
import laporan

# ---------------------------------------------------------------- konfigurasi

LOGO_PATH = Path(__file__).resolve().parent / "assets" / "logo.png"
LOGO_URI = (
    "data:image/png;base64," + base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    if LOGO_PATH.exists()
    else ""
)
LOGO_IMG_HTML = (
    f'<img src="{LOGO_URI}" alt="Ultra Laundry" '
    'style="width:100%;height:100%;object-fit:contain;border-radius:14px;display:block;background:#fff" />'
    if LOGO_URI
    else "🧺"
)
LOGO_HERO_HTML = (
    f'<img class="hero-logo" src="{LOGO_URI}" alt="Logo Ultra Laundry" />'
    if LOGO_URI
    else '<div class="hero-emoji">🏠</div>'
)

# Identitas tim pengembang (ditampilkan pada halaman Beranda).
TIM = {
    "nama": "Team 1",
    "anggota": [
        ("Deyra Taftiar M. B", "4.52.24.3.06"),
        ("Haikal Ronaldo Napitupulu", "4.52.24.3.11"),
        ("Latifa Nafiah Putri", "4.52.24.3.14"),
        ("Revalia Apria Sisviyanti", "4.52.24.3.23"),
    ],
    "dosen": "Dwi Budi Santoso, S.Kom., M.Kom",
}

st.set_page_config(
    page_title="Ultra Laundry",
    page_icon=Image.open(LOGO_PATH) if LOGO_PATH.exists() else "🧺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------- gaya/CSS

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --ul-primary:   #2563EB;
    --ul-primary-d:#1D4ED8;
    --ul-accent:    #06B6D4;
    --ul-ink:       #0F172A;
    --ul-muted:     #64748B;
    --ul-line:      #E2E8F0;
    --ul-bg:        #F8FAFC;
}

html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif; }

/* ---------- Latar aplikasi ---------- */
.stApp {
    background:
        radial-gradient(1100px 520px at 12% -12%, rgba(37,99,235,.10), transparent 60%),
        radial-gradient(900px 480px at 92% -6%, rgba(6,182,212,.12), transparent 62%),
        var(--ul-bg);
}
.block-container { padding-top: 2.1rem; padding-bottom: 3rem; max-width: 1400px; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0B1B36 0%, #10254A 55%, #0E2A4D 100%);
    border-right: none;
}
[data-testid="stSidebar"] * { color: #E2E8F0; }
[data-testid="stSidebarUserInfo"] { display: none; }
[data-testid="stSidebar"] hr { border-color: rgba(226,232,240,.18); }

.brand {
    display: flex; align-items: center; gap: .75rem;
    padding: .2rem 0 .9rem 0;
}
.brand-logo {
    width: 46px; height: 46px; flex: 0 0 46px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.45rem; border-radius: 14px;
    background: linear-gradient(135deg, var(--ul-primary), var(--ul-accent));
    box-shadow: 0 8px 20px rgba(37,99,235,.45);
}
.brand-text { line-height: 1.15; }
.brand-name { font-weight: 800; font-size: 1.06rem; letter-spacing: .2px; color: #fff; }
.brand-sub  { font-size: .72rem; color: #93C5FD; letter-spacing: .12em; text-transform: uppercase; }

/* Navigasi radio di sidebar */
[data-testid="stSidebar"] [role="radiogroup"] { gap: .3rem; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: .58rem .8rem; border-radius: 12px;
    transition: background .16s ease, transform .16s ease;
    cursor: pointer; font-weight: 600; font-size: .93rem;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(255,255,255,.08); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(135deg, var(--ul-primary), var(--ul-accent));
    color: #fff !important; box-shadow: 0 6px 16px rgba(37,99,235,.42);
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color: #fff !important; }
[data-testid="stSidebar"] [role="radiogroup"] [data-testid="stMarkdownContainer"] p {
    font-size: .93rem;
}
[data-testid="stSidebar"] .stCaption { color: #94A3B8 !important; }

/* ---------- Hero / judul halaman ---------- */
.hero {
    display: flex; align-items: center; gap: 1rem;
    background: linear-gradient(120deg, #1D4ED8 0%, #2563EB 45%, #06B6D4 100%);
    border-radius: 20px; padding: 1.35rem 1.6rem;
    box-shadow: 0 16px 38px rgba(37,99,235,.28);
    margin-bottom: 1.35rem;
}
.hero-emoji {
    font-size: 2.4rem; line-height: 1;
    background: rgba(255,255,255,.18);
    padding: .6rem .75rem; border-radius: 16px;
    border: 1px solid rgba(255,255,255,.28);
}
.hero-title { font-weight: 800; font-size: 1.5rem; color: #fff; line-height: 1.2; }
.hero-desc  { color: rgba(255,255,255,.88); font-size: .88rem; margin-top: .2rem; }

/* ---------- Kartu metric ---------- */
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid var(--ul-line);
    border-radius: 18px;
    padding: 1.05rem 1.15rem 1rem 1.15rem;
    box-shadow: 0 6px 20px rgba(15,23,42,.06);
    transition: transform .16s ease, box-shadow .16s ease;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 14px 32px rgba(15,23,42,.11);
}
[data-testid="stMetricLabel"] p { font-size: .78rem; font-weight: 600; color: var(--ul-muted) !important; text-transform: uppercase; letter-spacing: .05em; }
[data-testid="stMetricValue"] { font-size: 1.62rem !important; font-weight: 800 !important; color: var(--ul-ink) !important; }
[data-testid="stMetricDelta"] { font-size: .8rem !important; }

/* ---------- Sub-judul section ---------- */
.section-title {
    display: flex; align-items: center; gap: .55rem;
    font-weight: 700; font-size: 1.03rem; color: var(--ul-ink);
    margin: .35rem 0 .6rem 0;
}
.section-title span.bar {
    display: inline-block; width: 5px; height: 20px; border-radius: 4px;
    background: linear-gradient(180deg, var(--ul-primary), var(--ul-accent));
}

/* ---------- Panel nota ---------- */
.nota {
    background: #FFFFFF; border: 1px solid var(--ul-line);
    border-radius: 18px; padding: 1.25rem 1.4rem;
    box-shadow: 0 8px 26px rgba(15,23,42,.07);
}
.nota-head {
    display: flex; justify-content: space-between; align-items: flex-start;
    border-bottom: 2px dashed var(--ul-line); padding-bottom: .8rem; margin-bottom: .9rem;
}
.nota-kode { font-weight: 800; font-size: 1.2rem; color: var(--ul-ink); }
.nota-total { font-weight: 800; font-size: 1.35rem; color: var(--ul-primary); }
.nota-meta { font-size: .85rem; color: var(--ul-muted); line-height: 1.55; }
.nota-kaki { margin-top: .9rem; padding-top: .8rem; border-top: 2px dashed var(--ul-line);
             font-size: .8rem; color: var(--ul-muted); text-align: center; }

/* ---------- Badge ---------- */
.badge {
    display: inline-block; padding: .16rem .6rem; border-radius: 999px;
    font-size: .73rem; font-weight: 700; letter-spacing: .02em;
}
.badge-ok   { background: #DCFCE7; color: #15803D; }
.badge-off  { background: #F1F5F9; color: #64748B; }

/* ---------- Tombol ---------- */
.stButton > button {
    border-radius: 11px; font-weight: 700; border: 1px solid transparent;
    transition: transform .14s ease, box-shadow .14s ease, filter .14s ease;
}
.stButton > button:hover { transform: translateY(-1px); box-shadow: 0 8px 18px rgba(37,99,235,.22); }
/* tombol primary mengikuti tema biru aplikasi */
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"],
.stFormSubmitButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--ul-primary), var(--ul-primary-d));
    border-color: transparent;
    box-shadow: 0 6px 16px rgba(37,99,235,.32);
}
.stButton > button[kind="primary"]:hover,
.stFormSubmitButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, var(--ul-primary-d), var(--ul-primary));
    box-shadow: 0 10px 22px rgba(37,99,235,.42);
}
.stDownloadButton > button { border-radius: 11px; font-weight: 700; }

/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"] { gap: .35rem; border-bottom: 1px solid var(--ul-line); }
.stTabs [data-baseweb="tab"] {
    border-radius: 10px 10px 0 0; font-weight: 700; font-size: .9rem; padding: .5rem .95rem;
}
.stTabs [aria-selected="true"] { color: var(--ul-primary) !important; }

/* ---------- Tabel ---------- */
[data-testid="stDataFrame"] {
    border-radius: 14px; overflow: hidden;
    border: 1px solid var(--ul-line);
    box-shadow: 0 4px 16px rgba(15,23,42,.05);
}

/* ---------- Input ---------- */
[data-testid="stTextInput"] label, [data-testid="stNumberInput"] label,
[data-testid="stSelectbox"] label, [data-testid="stDateInput"] label {
    font-weight: 700; font-size: .82rem; color: var(--ul-ink);
}

/* ---------- Info / pesan ---------- */
[data-testid="stAlert"] { border-radius: 14px; border: 1px solid transparent; }
[data-testid="stAlertContainer"] { border-radius: 14px; }

/* ---------- Logo di hero ---------- */
.hero-logo {
    width: 54px; height: 54px; flex: 0 0 54px;
    border-radius: 14px; object-fit: contain;
    background: #fff; padding: 4px;
    border: 1px solid rgba(255,255,255,.30);
    box-shadow: 0 6px 16px rgba(0,0,0,.16);
}

/* ---------- Kartu ber-border (st.container border=True) ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px;
    border-color: var(--ul-line);
    box-shadow: 0 4px 16px rgba(15,23,42,.05);
}

/* ---------- Responsif: tablet & HP ---------- */
@media (max-width: 900px) {
    .block-container { padding-top: 1.5rem; padding-left: 1.1rem; padding-right: 1.1rem; }
    .hero { padding: 1.1rem 1.25rem; gap: .8rem; }
    .hero-title { font-size: 1.3rem; }
}
@media (max-width: 640px) {
    .block-container { padding-top: 1.1rem; padding-left: .8rem; padding-right: .8rem; padding-bottom: 2rem; }
    .hero { flex-direction: column; align-items: flex-start; gap: .55rem;
            padding: 1rem 1.1rem; border-radius: 16px; margin-bottom: 1rem; }
    .hero-emoji { font-size: 1.9rem; padding: .45rem .6rem; }
    .hero-logo { width: 46px; height: 46px; flex-basis: 46px; }
    .hero-title { font-size: 1.18rem; }
    .hero-desc  { font-size: .82rem; }
    [data-testid="stMetric"] { padding: .85rem .95rem; border-radius: 14px; }
    [data-testid="stMetricValue"] { font-size: 1.35rem !important; }
    [data-testid="stMetricLabel"] p { font-size: .72rem; }
    .section-title { font-size: .95rem; }
    .nota { padding: 1rem 1.05rem; border-radius: 14px; }
    .nota-kode { font-size: 1.05rem; }
    .nota-total { font-size: 1.15rem; }
    .stTabs [data-baseweb="tab"] { padding: .45rem .65rem; font-size: .82rem; }
    [data-testid="stColumn"] { margin-bottom: .35rem; }
}

/* ---------- Scrollbar khas aplikasi ---------- */
* { scrollbar-width: thin; scrollbar-color: #2563EB rgba(37,99,235,.08); }
*::-webkit-scrollbar { width: 10px; height: 10px; }
*::-webkit-scrollbar-track { background: rgba(37,99,235,.06); border-radius: 8px; }
*::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #2563EB, #06B6D4);
    border-radius: 8px; border: 2px solid transparent; background-clip: padding-box;
}
*::-webkit-scrollbar-thumb:hover { background: linear-gradient(180deg, #1D4ED8, #0891B2); background-clip: padding-box; }
[data-testid="stSidebar"] *::-webkit-scrollbar-thumb { background: rgba(125,211,252,.4); background-clip: padding-box; }

/* ---------- Polish modern: metric glass + hero shine ---------- */
[data-testid="stMetric"] { position: relative; overflow: hidden; backdrop-filter: blur(6px); }
[data-testid="stMetric"]::before {
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, var(--ul-primary), var(--ul-accent));
    opacity: .85;
}
.hero { position: relative; overflow: hidden; }
.hero::after {
    content: ""; position: absolute; top: 0; bottom: 0; width: 45%;
    left: -60%; transform: skewX(-18deg);
    background: linear-gradient(90deg, transparent, rgba(255,255,255,.16), transparent);
    animation: hero-shine 5.5s ease-in-out infinite;
    pointer-events: none;
}
@keyframes hero-shine { 0% { left: -60%; } 55% { left: 130%; } 100% { left: 130%; } }

/* ---------- Panel tim (glass dark, modern) ---------- */
.team {
    position: relative; overflow: hidden; border-radius: 24px; margin-top: .4rem;
    background: linear-gradient(135deg, #0B1B36 0%, #10254A 45%, #0E2A4D 100%);
    border: 1px solid rgba(148,197,255,.16);
    box-shadow: 0 24px 60px rgba(11,27,54,.35);
}
.team-aurora { position: absolute; border-radius: 50%; filter: blur(60px); opacity: .5; pointer-events: none; }
.team-aurora.a1 { width: 340px; height: 340px; top: -120px; left: -80px;
    background: radial-gradient(circle, rgba(37,99,235,.55), transparent 70%); }
.team-aurora.a2 { width: 300px; height: 300px; bottom: -120px; right: -60px;
    background: radial-gradient(circle, rgba(6,182,212,.5), transparent 70%); }
.team-inner { position: relative; padding: 1.6rem 1.7rem 1.5rem; }
.team-eyebrow {
    display: inline-flex; align-items: center; gap: .45rem;
    font-size: .72rem; font-weight: 700; letter-spacing: .16em;
    text-transform: uppercase; color: #7DD3FC;
}
.team-eyebrow .dot { width: 7px; height: 7px; border-radius: 50%; background: #22D3EE; box-shadow: 0 0 12px #22D3EE; }
.team-titlerow { display: flex; align-items: center; gap: .7rem; margin-top: .5rem; flex-wrap: wrap; }
.team-title {
    margin: 0; font-size: 1.7rem; font-weight: 800; letter-spacing: -.02em;
    background: linear-gradient(90deg, #fff, #BAE6FD);
    -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
}
.team-count {
    font-size: .74rem; font-weight: 700; color: #BAE6FD;
    background: rgba(125,211,252,.14); border: 1px solid rgba(125,211,252,.3);
    padding: .22rem .6rem; border-radius: 999px;
}
.team-desc { margin: .4rem 0 0; color: #94A3B8; font-size: .86rem; }
.team-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: .9rem; margin-top: 1.3rem; }
.member {
    position: relative; overflow: hidden; border-radius: 18px; padding: 1.05rem 1.05rem 1rem;
    background: rgba(255,255,255,.05); border: 1px solid rgba(148,197,255,.14);
    backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
    transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease, background .18s ease;
}
.member::before { content: ""; position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, var(--m1), var(--m2)); opacity: .9; }
.member:hover {
    transform: translateY(-4px); background: rgba(255,255,255,.09);
    border-color: rgba(148,197,255,.32); box-shadow: 0 16px 36px rgba(0,0,0,.35);
}
.member-top { display: flex; justify-content: space-between; align-items: flex-start; }
.member-avatar {
    width: 52px; height: 52px; border-radius: 16px;
    display: flex; align-items: center; justify-content: center;
    font-weight: 800; font-size: 1.1rem; color: #fff;
    background: linear-gradient(135deg, var(--m1), var(--m2));
    border: 2px solid rgba(255,255,255,.25); box-shadow: 0 8px 20px rgba(0,0,0,.3);
}
.member-index { font-size: .72rem; font-weight: 700; color: rgba(186,230,253,.5);
    font-variant-numeric: tabular-nums; letter-spacing: .08em; }
.member-name { margin-top: .8rem; font-weight: 700; font-size: .95rem; color: #F1F5F9; line-height: 1.3; }
.member-nim {
    margin-top: .35rem; display: inline-block; font-size: .76rem; font-weight: 600; color: #BAE6FD;
    background: rgba(125,211,252,.12); border: 1px solid rgba(125,211,252,.22);
    padding: .18rem .5rem; border-radius: 8px;
    font-variant-numeric: tabular-nums; letter-spacing: .04em;
}
.team-dosen {
    display: flex; align-items: center; gap: .85rem; margin-top: 1.35rem; padding: .95rem 1.1rem;
    border-radius: 16px; border: 1px solid rgba(125,211,252,.22);
    background: linear-gradient(90deg, rgba(37,99,235,.18), rgba(6,182,212,.14));
}
.dosen-badge {
    width: 44px; height: 44px; flex: 0 0 44px; border-radius: 14px;
    display: flex; align-items: center; justify-content: center; font-size: 1.3rem;
    background: linear-gradient(135deg, #F59E0B, #FBBF24); box-shadow: 0 8px 20px rgba(245,158,11,.35);
}
.dosen-label { font-size: .7rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: #7DD3FC; }
.dosen-nama { font-size: 1rem; font-weight: 700; color: #fff; margin-top: .15rem; }
@media (max-width: 640px) {
    .team-inner { padding: 1.2rem 1.15rem; }
    .team-title { font-size: 1.4rem; }
    .team-dosen { flex-wrap: wrap; }
}

/* ---------- Halaman login ---------- */
.login-head {
    display: flex; align-items: center; gap: .9rem;
    background: linear-gradient(120deg, #0B1B36 0%, #10254A 55%, #0E2A4D 100%);
    border-radius: 20px; padding: 1.3rem 1.4rem;
    box-shadow: 0 16px 38px rgba(15,23,42,.30);
    margin-bottom: 1.1rem;
}
.login-logo {
    width: 54px; height: 54px; flex: 0 0 54px; border-radius: 16px;
    overflow: hidden; background: #fff; padding: 4px;
    box-shadow: 0 8px 20px rgba(37,99,235,.45);
}
.login-title { font-weight: 800; font-size: 1.25rem; color: #fff; letter-spacing: .02em; }
.login-sub { font-size: .78rem; color: #93C5FD; letter-spacing: .1em; text-transform: uppercase; margin-top: .15rem; }

/* ---------- Kartu user di sidebar ---------- */
.sb-user { display: flex; align-items: center; gap: .65rem; margin-bottom: .7rem; }
.sb-user-ava {
    width: 40px; height: 40px; flex: 0 0 40px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center; font-size: 1.1rem;
    background: rgba(56,189,248,.16); border: 1px solid rgba(125,211,252,.25);
}
.sb-user-nama { font-weight: 700; font-size: .9rem; color: #fff; line-height: 1.2; }
.sb-user-user { font-size: .74rem; color: #93C5FD; }

/* ---------- Tabel hak akses (Panduan Akses) ---------- */
.akses-wrap {
    background: #FFFFFF;
    border: 1px solid var(--ul-line);
    border-radius: 18px;
    box-shadow: 0 10px 30px rgba(15,23,42,.07);
    overflow: hidden;
    margin-bottom: 1rem;
}
.akses-table { width: 100%; border-collapse: collapse; font-size: .9rem; }
.akses-table thead th {
    background: linear-gradient(135deg, #1D4ED8 0%, #2563EB 55%, #06B6D4 100%);
    color: #fff; font-weight: 700; text-align: center;
    padding: .82rem .9rem; letter-spacing: .02em; white-space: nowrap;
}
.akses-table thead th:first-child { text-align: left; }
.akses-table tbody td { padding: .6rem .9rem; border-top: 1px solid var(--ul-line); }
.akses-table tbody tr:nth-child(even) { background: #F8FAFC; }
.akses-table tbody tr:hover { background: #EFF6FF; }
.akses-table td.tindakan { color: var(--ul-ink); font-weight: 600; }
.akses-table td.pusat { text-align: center; white-space: nowrap; }
.akses-pill {
    display: inline-block; min-width: 60px; padding: .18rem .55rem;
    border-radius: 999px; font-size: .76rem; font-weight: 700; text-align: center;
}
.akses-boleh { background: #DCFCE7; color: #15803D; }
.akses-tidak { background: #FEE2E2; color: #B91C1C; }
@media (max-width: 640px) {
    .akses-wrap { overflow-x: auto; }
    .akses-table { min-width: 520px; }
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------------------------------------------ utilitas
#
# Kendali akses (matriks IZIN, label peran, menu, dan penjaga aksi) berada di
# ``keamanan.py`` agar aturan keamanan tidak terduplikasi di lapisan tampilan.

KASIR, MANAGER, OWNER = keamanan.KASIR, keamanan.MANAGER, keamanan.OWNER
IZIN = keamanan.IZIN
LABEL_PERAN = keamanan.LABEL_PERAN
MATRIKS_IZIN = keamanan.MATRIKS_IZIN
boleh = keamanan.boleh
menu_untuk = keamanan.menu_untuk
peran_sekarang = keamanan.peran_sekarang


def butuh(tindakan: str) -> bool:
    """Penjaga aksi: delegasi ke ``keamanan.butuh()`` dengan peran sesi aktif.

    Wrapper tipis ini mempertahankan titik uji ``app.peran_sekarang`` dan
    memastikan setiap halaman tetap memanggil ``butuh(...)`` sebelum merender.
    """
    return keamanan.butuh(tindakan, peran=peran_sekarang())


def rupiah(nilai) -> str:
    """Format angka menjadi mata uang Rupiah, mis. 117000 -> 'Rp117.000'."""
    try:
        return f"Rp{int(round(float(nilai))):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "Rp0"


def format_berat(nilai) -> str:
    """Format berat, buang angka nol di belakang koma."""
    try:
        return f"{float(nilai):g} kg"
    except (TypeError, ValueError):
        return "0 kg"


# Kategori yang dihitung per satuan (pcs), bukan per kilogram.
KATEGORI_PCS = {"boneka", "sprei"}


def satuan_bawaan(nama_kategori: str) -> str:
    """Satuan bawaan layanan berdasarkan kategorinya.

    Boneka dan Sprei dicatat per satuan (pcs); selain itu per kilogram (kg).
    """
    return "pcs" if nama_kategori.strip().lower() in KATEGORI_PCS else "kg"


def label_qty(satuan: str) -> str:
    """Label kolom jumlah mengikuti satuan layanan."""
    return "Jumlah (pcs)" if satuan == "pcs" else "Berat (kg)"


def html_tim() -> str:
    """Membangun panel tim pengembang (glass dark) untuk halaman Beranda."""
    warna = [
        ("#06B6D4", "#22D3EE"),
        ("#2563EB", "#60A5FA"),
        ("#8B5CF6", "#D946EF"),
        ("#F59E0B", "#FBBF24"),
    ]
    anggota_html = ""
    for i, (nama, nim) in enumerate(TIM["anggota"]):
        inisial = "".join(kata[0] for kata in nama.split()[:2]).upper()
        m1, m2 = warna[i % len(warna)]
        anggota_html += f"""
          <article class="member" style="--m1:{m1};--m2:{m2}">
            <div class="member-top">
              <div class="member-avatar">{inisial}</div>
              <span class="member-index">{i + 1:02d}</span>
            </div>
            <div class="member-name">{nama}</div>
            <div class="member-nim">{nim}</div>
          </article>"""
    dosen = TIM["dosen"] or "—"
    return f"""
    <section class="team">
      <div class="team-aurora a1"></div>
      <div class="team-aurora a2"></div>
      <div class="team-inner">
        <header>
          <div class="team-eyebrow"><span class="dot"></span> Tim Pengembang</div>
          <div class="team-titlerow">
            <h2 class="team-title">{TIM['nama']}</h2>
            <span class="team-count">{len(TIM['anggota'])} anggota</span>
          </div>
          <p class="team-desc">Sistem Administrasi Transaksi Ultra Laundry — dirancang &amp; dibangun bersama.</p>
        </header>
        <div class="team-grid">{anggota_html}
        </div>
        <footer class="team-dosen">
          <div class="dosen-badge">🎓</div>
          <div>
            <div class="dosen-label">Dosen Pengampu</div>
            <div class="dosen-nama">{dosen}</div>
          </div>
        </footer>
      </div>
    </section>"""


def pesan_database(e: Exception) -> str:
    """Menerjemahkan galat SQLite menjadi kalimat yang mudah dipahami."""
    teks = str(e)
    if "UNIQUE" in teks.upper():
        return "Data sudah ada — kode layanan, nama kategori, atau nomor HP kembar."
    if "FOREIGN KEY" in teks.upper():
        return "Data masih dipakai oleh nota lama, jadi tidak bisa dihapus."
    if "CHECK" in teks.upper():
        return "Isian tidak memenuhi aturan database (kosong, negatif, atau format salah)."
    return f"Database menolak data: {e}"


def bersihkan_keranjang() -> None:
    st.session_state.keranjang = []


# --------------------------------------------------------- pesan flash

def flash(pesan: str, jenis: str = "success") -> None:
    """Menyimpan pesan notifikasi agar tetap tampil setelah st.rerun().

    Perintah ``st.rerun()`` menghapus seluruh elemen yang sudah dirender,
    termasuk ``st.success``/``st.error``. Karena itu pesannya disimpan dulu di
    ``session_state`` lalu ditampilkan lagi pada render berikutnya.
    """
    st.session_state.flash = (pesan, jenis)


def tampilkan_flash() -> None:
    """Menampilkan pesan flash yang tersimpan (jika ada) lalu membersihkannya."""
    data = st.session_state.pop("flash", None)
    if not data:
        return
    pesan, jenis = data
    if jenis == "error":
        st.error(pesan)
    elif jenis == "warning":
        st.warning(pesan)
    elif jenis == "info":
        st.info(pesan)
    else:
        st.success(pesan)


def audit(user: dict | None, aksi: str, entitas: str,
          id_referensi: str | int | None = None, detail: str = "-") -> None:
    """Helper mencatat audit; aman dipanggil meski user belum login."""
    if user is None:
        database.catat_audit(None, "anonymous", aksi, entitas, id_referensi, detail)
    else:
        database.catat_audit(
            user.get("id_user"), user.get("username", "unknown"),
            aksi, entitas, id_referensi, detail,
        )


# ----------------------------------------------------------------------- auth

def halaman_login() -> None:
    _, tengah, _ = st.columns([1, 1.15, 1])
    with tengah:
        st.markdown(
            f"""
            <div class="login-head">
              <div class="login-logo">{LOGO_IMG_HTML}</div>
              <div>
                <div class="login-title">ULTRA LAUNDRY</div>
                <div class="login-sub">Sistem Administrasi Transaksi</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        tab_masuk, tab_daftar = st.tabs(["🔑 Masuk", "📝 Daftar Akun"])

        with tab_masuk:
            with st.form("form_login", border=True):
                st.markdown("#### Masuk ke aplikasi")
                username = st.text_input(
                    "Username", placeholder="admin / deyra / haikal / ...", key="login_username"
                )
                password = st.text_input(
                    "Password", type="password", placeholder="••••••••", key="login_password"
                )
                masuk = st.form_submit_button("Masuk", type="primary", width="stretch")
            if masuk:
                user = database.cek_login(username, password)
                if user is None:
                    audit(None, "GAGAL_LOGIN", "AUTH",
                          detail=f"username={username.strip().lower() or '-'}")
                    st.error("❌ Username atau password salah.")
                else:
                    st.session_state.user = user
                    st.session_state.keranjang = []
                    st.session_state.pop("menu_utama", None)
                    audit(user, "LOGIN", "AUTH",
                          detail=f"nama={user['nama_lengkap']}; role={user['role']}")
                    st.rerun()

        with tab_daftar:
            st.info(
                "🔐 **Pembuatan akun hanya oleh Manager.** Sesuai pemisahan tugas, "
                "penetapan akun dilakukan Manager melalui menu **🔐 Kelola Akun** "
                "setelah login. Tidak ada pendaftaran akun publik."
            )

        st.markdown("### 🧪 Akun Demo")
        demo = pd.DataFrame(
            [
                ("Owner", "admin", "admin123"),
                ("Manager", "manager", "Manajerksr0"),
                ("Kasir", "deyra", "Deyraksr1"),
                ("Kasir", "haikal", "Haikalksr2"),
                ("Kasir", "latifa", "Latifaksr3"),
                ("Kasir", "reva", "Revaksr4"),
            ],
            columns=["Peran", "Username", "Password"],
        )
        st.dataframe(demo, hide_index=True, width="stretch")
        st.caption("Khusus demo/tugas — segera ganti password sebelum aplikasi dipakai sungguhan.")


# -------------------------------------------------------------------- sidebar

def menu_untuk(peran: str) -> list[str]:
    """Menyusun menu navigasi sesuai izin peran.

    Menu dibangun dari matriks ``IZIN`` sehingga tidak mungkin ada peran
    yang melihat menu untuk tindakan yang tidak boleh dilakukannya.
    """
    daftar: list[str] = []

    if boleh(peran, "dasbor_owner"):
        daftar.append("🏠  Beranda")
        daftar.append("📊  Laporan")

    if boleh(peran, "catat_nota"):
        daftar.append("🛒  Kasir")

    if boleh(peran, "lihat_pelanggan"):
        daftar.append("👥  Data Pelanggan")

    if boleh(peran, "kelola_barang"):
        daftar.append("🧺  Kategori & Layanan")

    if boleh(peran, "kelola_akun"):
        daftar.append("🔐  Kelola Akun")

    if boleh(peran, "dasbor_owner"):
        daftar.append("🔒  Jejak Audit")
        daftar.append("📘  Panduan Akses")

    return daftar or ["🛒  Kasir"]


def bangun_sidebar() -> str:
    with st.sidebar:
        st.markdown(
            f"""
            <div class="brand">
              <div class="brand-logo">{LOGO_IMG_HTML}</div>
              <div class="brand-text">
                <div class="brand-name">ULTRA LAUNDRY</div>
                <div class="brand-sub">Administrasi Transaksi</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("---")
        st.markdown("**🧭 NAVIGASI**")
        u = st.session_state.get("user", {})
        peran = u.get("role", "")
        menu = st.radio(
            "Menu utama",
            menu_untuk(peran),
            label_visibility="collapsed",
            key="menu_utama",
        )
        st.markdown("---")
        label_peran = LABEL_PERAN.get(peran, "Tamu")
        ikon_peran = {"owner": "👑", "manager": "🗂️", "kasir": "🧑‍💼"}.get(peran, "👤")
        badge = {
            OWNER: "baca-saja laporan",
            MANAGER: "kelola data & akun",
            KASIR: "akses kasir",
        }.get(peran, "tamu")
        st.markdown(
            f"""
            <div class="sb-user">
              <div class="sb-user-ava">{ikon_peran}</div>
              <div>
                <div class="sb-user-nama">{escape(u.get('nama_lengkap', ''))}</div>
                <div class="sb-user-user">@{escape(u.get('username', ''))} · {label_peran}</div>
                <div class="sb-user-user" style="color:#7DD3FC;font-size:.7rem">({badge})</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander("🔑 Ubah password"):
            with st.form("form_ubah_pw", border=False):
                pw_lama = st.text_input("Password lama", type="password", key="pw_lama")
                pw_baru = st.text_input("Password baru", type="password", key="pw_baru")
                pw_ulang = st.text_input("Ulangi password baru", type="password", key="pw_ulang")
                simpan_pw = st.form_submit_button("Simpan password baru", type="primary", width="stretch")
            if simpan_pw:
                if len(pw_baru) < 6:
                    st.error("Password baru minimal 6 karakter.")
                elif pw_baru != pw_ulang:
                    st.error("Konfirmasi password baru tidak sama.")
                elif database.ubah_password(u["id_user"], pw_lama, pw_baru):
                    audit(u, "UBAH_PASSWORD", "USER", id_referensi=u["id_user"])
                    st.success("✅ Password berhasil diganti.")
                else:
                    audit(u, "GAGAL_UBAH_PASSWORD", "USER", id_referensi=u["id_user"],
                          detail="alasan=password_lama_salah")
                    st.error("❌ Password lama salah.")
        if st.button("🚪 Keluar", width="stretch"):
            audit(u, "LOGOUT", "AUTH", detail=f"nama={u.get('nama_lengkap', '-')}")
            st.session_state.pop("user", None)
            st.session_state.pop("keranjang", None)
            st.session_state.pop("menu_utama", None)
            st.rerun()
        st.markdown("---")
        st.markdown(
            """
            <div style="font-size:.78rem;color:#94A3B8;line-height:1.6">
                <b>Ultra Laundry</b><br>
                Sistem Administrasi Transaksi<br>
               Database · <code>laundry.db</code><br><br>
                <span style="color:#64748B">Data tersimpan otomatis di SQLite
                dan tetap ada walau aplikasi ditutup.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    return menu


# ------------------------------------------------------------------- BERANDA

def halaman_beranda() -> None:
    if not butuh("dasbor_owner"):
        return
    tampilkan_flash()
    st.markdown(
        f"""
        <div class="hero">
          {LOGO_HERO_HTML}
          <div>
            <div class="hero-title">Dashboard Ultra Laundry</div>
            <div class="hero-desc">Ringkasan omzet, transaksi, dan aktivitas laundry hari ini.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    r = laporan.ringkasan()

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.metric(
            "💰 Total Omzet",
            rupiah(r["total_pendapatan"]),
            delta=f"{rupiah(r['pendapatan_hari_ini'])} hari ini",
            delta_color="off",
            border=True,
        )
    with k2:
        st.metric(
            "🧾 Jumlah Nota",
            f"{r['jumlah_transaksi']:,}".replace(",", "."),
            delta=f"{r['transaksi_hari_ini']} nota hari ini",
            delta_color="off",
            border=True,
        )
    with k3:
        st.metric(
            "👥 Jumlah Pelanggan",
            f"{r['jumlah_pelanggan']:,}".replace(",", "."),
            border=True,
        )
    with k4:
        st.metric(
            "🧺 Layanan Aktif",
            f"{r['jumlah_layanan']:,}".replace(",", "."),
            delta=f"{r['jumlah_kategori']} kategori",
            delta_color="off",
            border=True,
        )

    st.markdown("")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.metric("⚖️ Total Qty Dicuci", f"{r['total_berat']:g}", border=True)
    with s2:
        st.metric("📊 Rata-rata per Nota", rupiah(r["rata_rata_nota"]), border=True)
    with s3:
        st.metric("📅 Nota Hari Ini", f"{r['transaksi_hari_ini']}", border=True)

    st.markdown("")
    st.markdown(
        '<div class="section-title"><span class="bar"></span>📅 Omzet per Rentang Waktu</div>',
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        hari_ini = date.today()
        awal_db, akhir_db = laporan.rentang_tanggal_transaksi()
        if "omzet_range" not in st.session_state:
            st.session_state.omzet_range = (hari_ini - timedelta(days=29), hari_ini)

        pr1, pr2, pr3, pr4 = st.columns(4)
        with pr1:
            if st.button("7 Hari", width="stretch", key="omzet_7"):
                st.session_state.omzet_range = (hari_ini - timedelta(days=6), hari_ini)
        with pr2:
            if st.button("30 Hari", width="stretch", key="omzet_30"):
                st.session_state.omzet_range = (hari_ini - timedelta(days=29), hari_ini)
        with pr3:
            if st.button("Bulan Ini", width="stretch", key="omzet_bulan"):
                st.session_state.omzet_range = (hari_ini.replace(day=1), hari_ini)
        with pr4:
            if st.button("Semua Data", width="stretch", key="omzet_semua"):
                if awal_db and akhir_db:
                    st.session_state.omzet_range = (
                        date.fromisoformat(awal_db), date.fromisoformat(akhir_db)
                    )

        rentang = st.date_input(
            "Pilih rentang tanggal", key="omzet_range", format="DD/MM/YYYY"
        )
        if isinstance(rentang, (tuple, list)):
            mulai, sampai = rentang[0], rentang[-1]
        else:
            mulai = sampai = rentang
        if mulai > sampai:
            mulai, sampai = sampai, mulai

        omzet = laporan.omzet_rentang(mulai.isoformat(), sampai.isoformat())
        st.caption(
            f"Menampilkan omzet **{mulai.strftime('%d %b %Y')}** – **{sampai.strftime('%d %b %Y')}**."
        )
        o1, o2, o3, o4 = st.columns(4)
        with o1:
            st.metric("💰 Omzet Rentang", rupiah(omzet["total_pendapatan"]), border=True)
        with o2:
            st.metric(
                "🧾 Jumlah Nota",
                f"{omzet['jumlah_transaksi']:,}".replace(",", "."),
                border=True,
            )
        with o3:
            st.metric("⚖️ Total Qty", f"{omzet['total_berat']:g}", border=True)
        with o4:
            st.metric("📊 Rata-rata / Nota", rupiah(omzet["rata_rata_nota"]), border=True)

        tampilkan_perbandingan_periode(mulai, sampai, omzet)
        harian_rentang = laporan.pendapatan_per_hari_rentang(
            mulai.isoformat(), sampai.isoformat()
        )
        if harian_rentang:
            df = pd.DataFrame(harian_rentang).rename(
                columns={"tanggal": "Tanggal", "total": "Pendapatan (Rp)"}
            )
            st.line_chart(
                df.set_index("Tanggal")["Pendapatan (Rp)"], height=220, color="#2563EB"
            )
        else:
            st.info(
                "Tidak ada transaksi pada rentang ini. Coba preset **Semua Data** "
                "atau pilih rentang tanggal lain."
            )

    st.markdown("")
    st.markdown(
        '<div class="section-title"><span class="bar"></span>📊 Pendapatan & Aktivitas</div>',
        unsafe_allow_html=True,
    )

    g1, g2 = st.columns([1, 1])

    with g1:
        with st.container(border=True):
            st.markdown("**Pendapatan per Kategori**")
            per_kategori = laporan.pendapatan_per_kategori()
            if per_kategori:
                df = pd.DataFrame(per_kategori).rename(
                    columns={"nama_kategori": "Kategori", "total": "Pendapatan (Rp)", "berat": "Qty"}
                )
                df["Pendapatan (Rp)"] = df["Pendapatan (Rp)"].astype(float)
                st.bar_chart(df.set_index("Kategori")["Pendapatan (Rp)"], height=265, color="#2563EB")
            else:
                st.info("Belum ada transaksi untuk ditampilkan.")

    with g2:
        with st.container(border=True):
            st.markdown("**Pendapatan per Layanan**")
            per_layanan = laporan.pendapatan_per_layanan()
            if per_layanan:
                df = pd.DataFrame(per_layanan).rename(
                    columns={
                        "nama_layanan": "Layanan",
                        "nama_kategori": "Kategori",
                        "total": "Pendapatan (Rp)",
                        "berat": "Qty",
                    }
                )
                st.dataframe(
                    df[["Layanan", "Kategori", "Qty", "Pendapatan (Rp)"]],
                    hide_index=True,
                    width="stretch",
                    column_config={
                        "Qty": st.column_config.NumberColumn(format="%.1f"),
                        "Pendapatan (Rp)": st.column_config.NumberColumn(format="Rp %.0f"),
                    },
                )
            else:
                st.info("Belum ada layanan yang terjual.")

    with st.container(border=True):
        st.markdown("**Tren Pendapatan 14 Hari Terakhir**")
        harian = laporan.pendapatan_per_hari(14)
        if harian:
            df = pd.DataFrame(harian).rename(columns={"tanggal": "Tanggal", "total": "Pendapatan (Rp)"})
            st.line_chart(df.set_index("Tanggal")["Pendapatan (Rp)"], height=250, color="#06B6D4")
        else:
            st.info("Belum ada transaksi pada periode ini.")

    st.markdown("")
    t1, t2 = st.columns([1, 1])

    with t1:
        with st.container(border=True):
            st.markdown("**🕒 5 Transaksi Terbaru**")
            terbaru = laporan.transaksi_terbaru(5)
            if terbaru:
                df = pd.DataFrame(terbaru).rename(
                    columns={
                        "kode_nota": "Kode Nota",
                        "tanggal": "Tanggal",
                        "nama_pelanggan": "Pelanggan",
                        "total": "Total",
                    }
                )
                df["Total"] = df["Total"].apply(rupiah)
                st.dataframe(
                    df[["Kode Nota", "Tanggal", "Pelanggan", "Total"]],
                    hide_index=True,
                    width="stretch",
                )
            else:
                st.info("Belum ada transaksi.")

    with t2:
        with st.container(border=True):
            st.markdown("**🏆 Pelanggan Teratas**")
            teratas = laporan.pelanggan_teratas()
            if teratas:
                df = pd.DataFrame(teratas).rename(
                    columns={
                        "nama_pelanggan": "Pelanggan",
                        "no_hp": "No. HP",
                        "jumlah_nota": "Jumlah Nota",
                        "total": "Total",
                    }
                )
                df["Total"] = df["Total"].apply(rupiah)
                st.dataframe(
                    df[["Pelanggan", "No. HP", "Jumlah Nota", "Total"]],
                    hide_index=True,
                    width="stretch",
                )
            else:
                st.info("Belum ada pelanggan yang bertransaksi.")

    st.markdown("")
    st.markdown(html_tim(), unsafe_allow_html=True)


# ------------------------------------------------------- HALAMAN DATA PELANGGAN

def halaman_pelanggan() -> None:
    if not butuh("lihat_pelanggan"):
        return
    tampilkan_flash()
    boleh_kelola = boleh(peran_sekarang(), "kelola_pelanggan")
    st.markdown(
        """
        <div class="hero">
          <div class="hero-emoji">👥</div>
          <div>
            <div class="hero-title">Data Pelanggan</div>
            <div class="hero-desc">Kelola identitas pelanggan dan menelusuri riwayat transaksinya.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if boleh_kelola:
        daftar_tab = ["📋 Daftar Pelanggan", "➕ Tambah", "✏️ Ubah", "🗑️ Hapus", "🧾 Riwayat Transaksi"]
    else:
        # Kasir hanya membaca & mendaftarkan pelanggan (mis. saat nota pertama),
        # Owner hanya membaca.
        daftar_tab = ["📋 Daftar Pelanggan", "➕ Tambah", "🧾 Riwayat Transaksi"]

    tab_daftar, tab_tambah, *tab_lain = st.tabs(daftar_tab)
    if boleh_kelola:
        tab_ubah, tab_hapus, tab_riwayat = tab_lain
    else:
        tab_ubah = tab_hapus = None
        tab_riwayat = tab_lain[0]

    if not boleh_kelola:
        st.caption(
            "🔒 Peran **"
            f"{LABEL_PERAN.get(peran_sekarang(), '-')}** hanya dapat membaca data pelanggan; "
            "perubahan data pelanggan adalah kewenangan Manager."
        )

    # ------------------------------------------------------------- daftar
    with tab_daftar:
        cari = st.text_input(
            "🔍 Cari pelanggan (nama atau nomor HP)", key="cari_pelanggan", placeholder="Ketik nama / no. HP ..."
        )
        data = database.daftar_pelanggan(cari)
        st.markdown(
            '<div class="section-title"><span class="bar"></span>'
            f'Daftar Pelanggan ({len(data)})</div>',
            unsafe_allow_html=True,
        )
        if data:
            df = pd.DataFrame(data).rename(
                columns={
                    "id_pelanggan": "ID",
                    "nama_pelanggan": "Nama Pelanggan",
                    "no_hp": "No. HP",
                    "alamat": "Alamat",
                    "jumlah_nota": "Jumlah Nota",
                    "total_belanja": "Total Belanja",
                }
            )
            df["Total Belanja"] = df["Total Belanja"].apply(rupiah)
            st.dataframe(
                df[["ID", "Nama Pelanggan", "No. HP", "Alamat", "Jumlah Nota", "Total Belanja"]],
                hide_index=True,
                width="stretch",
                column_config={"ID": st.column_config.NumberColumn(format="%d")},
            )
            st.download_button(
                "⬇️ Unduh daftar pelanggan (CSV)",
                df.to_csv(index=False).encode("utf-8"),
                file_name="daftar_pelanggan.csv",
                mime="text/csv",
            )
        else:
            st.info("Belum ada data pelanggan. Gunakan tab **Tambah** untuk mendaftarkan pelanggan baru.")

    # -------------------------------------------------------------- tambah
    with tab_tambah:
        st.markdown(
            '<div class="section-title"><span class="bar"></span>Tambah Pelanggan Baru</div>',
            unsafe_allow_html=True,
        )
        with st.form("form_tambah_pelanggan", clear_on_submit=True, border=False):
            c1, c2 = st.columns(2)
            nama = c1.text_input(
                "Nama Pelanggan *", placeholder="Contoh: Nadine Azzahra", key="tp_nama"
            )
            no_hp = c2.text_input(
                "Nomor HP * (angka saja)", placeholder="Contoh: 081234567891", key="tp_hp"
            )
            alamat = st.text_input(
                "Alamat *", placeholder="Contoh: Jl. Banjarsari Selatan No. 12", key="tp_alamat"
            )
            st.markdown("")
            simpan = st.form_submit_button("💾 Simpan Pelanggan", type="primary")
        if simpan:
            if not nama.strip() or not no_hp.strip() or not alamat.strip():
                st.error("Nama, nomor HP, dan alamat wajib diisi.")
            elif not no_hp.strip().isdigit() or not 10 <= len(no_hp.strip()) <= 14:
                st.error("Nomor HP harus berupa angka dan terdiri dari 10 sampai 14 digit.")
            else:
                try:
                    id_pel = database.tambah_pelanggan(nama, no_hp, alamat)
                    audit(st.session_state.get("user"), "CREATE", "PELANGGAN",
                          id_referensi=id_pel,
                          detail=f"nama={nama.strip()}; hp={no_hp.strip()}")
                    flash(f"✅ Pelanggan **{nama.strip()}** berhasil disimpan.")
                    st.rerun()
                except sqlite3.IntegrityError as e:
                    audit(st.session_state.get("user"), "GAGAL_CREATE", "PELANGGAN",
                          detail=f"nama={nama.strip()}; alasan={pesan_database(e)}")
                    st.error(f"❌ Gagal menyimpan: {pesan_database(e)}")

    # --------------------------------------------------------------- ubah
    if tab_ubah is not None:
        with tab_ubah:
            st.markdown(
                '<div class="section-title"><span class="bar"></span>Ubah Data Pelanggan</div>',
                unsafe_allow_html=True,
            )
            semua = database.daftar_pelanggan()
            if not semua:
                st.info("Belum ada pelanggan yang dapat diubah.")
            else:
                peta_pel_ubah = {d["id_pelanggan"]: f'{d["nama_pelanggan"]} · {d["no_hp"]}' for d in semua}
                idx = st.selectbox(
                    "Pilih pelanggan", list(peta_pel_ubah), format_func=lambda i: peta_pel_ubah[i], key="ubah_pelanggan_pilih"
                )
                lama = database.pelanggan_ber_id(idx)
                with st.form("form_ubah_pelanggan", border=False):
                    c1, c2 = st.columns(2)
                    # key unik per pelanggan agar isi form ikut berubah saat
                    # pelanggan yang dipilih diganti.
                    nama = c1.text_input(
                        "Nama Pelanggan *", value=lama["nama_pelanggan"], key=f"up_nama_{idx}"
                    )
                    no_hp = c2.text_input("Nomor HP *", value=lama["no_hp"], key=f"up_hp_{idx}")
                    alamat = st.text_input("Alamat *", value=lama["alamat"], key=f"up_alamat_{idx}")
                    st.markdown("")
                    simpan = st.form_submit_button("💾 Simpan Perubahan", type="primary")
                if simpan:
                    if not nama.strip() or not no_hp.strip() or not alamat.strip():
                        st.error("Nama, nomor HP, dan alamat wajib diisi.")
                    elif not no_hp.strip().isdigit() or not 10 <= len(no_hp.strip()) <= 14:
                        st.error("Nomor HP harus berupa angka dan terdiri dari 10 sampai 14 digit.")
                    else:
                        try:
                            database.ubah_pelanggan(idx, nama, no_hp, alamat)
                            audit(st.session_state.get("user"), "UPDATE", "PELANGGAN",
                                  id_referensi=idx,
                                  detail=f"nama={nama.strip()}; hp={no_hp.strip()}")
                            flash("✅ Data pelanggan berhasil diperbarui.")
                            st.rerun()
                        except sqlite3.IntegrityError as e:
                            audit(st.session_state.get("user"), "GAGAL_UPDATE", "PELANGGAN",
                                  id_referensi=idx, detail=f"alasan={pesan_database(e)}")
                            st.error(f"❌ Gagal memperbarui: {pesan_database(e)}")

    # -------------------------------------------------------------- hapus
    if tab_hapus is not None:
        with tab_hapus:
            st.markdown(
                '<div class="section-title"><span class="bar"></span>Hapus Pelanggan</div>',
                unsafe_allow_html=True,
            )
            st.warning("Pelanggan yang masih memiliki nota transaksi **tidak bisa dihapus** (aturan ON DELETE RESTRICT).")
            semua = database.daftar_pelanggan()
            if not semua:
                st.info("Belum ada pelanggan yang dapat dihapus.")
            else:
                peta_pel_hapus = {d["id_pelanggan"]: f'{d["nama_pelanggan"]} · {d["no_hp"]}' for d in semua}
                idx = st.selectbox("Pilih pelanggan", list(peta_pel_hapus), format_func=lambda i: peta_pel_hapus[i], key="hapus_pelanggan_pilih")
                info = database.pelanggan_ber_id(idx)
                st.caption(f"{info['nama_pelanggan']} — {info['no_hp']} — {info['alamat']}")
                yakin = st.checkbox("Ya, saya yakin ingin menghapus pelanggan ini")
                if st.button("🗑️ Hapus Pelanggan", type="primary"):
                    if not yakin:
                        st.error("Centang kotak konfirmasi terlebih dahulu.")
                    else:
                        try:
                            if database.hapus_pelanggan(idx):
                                audit(st.session_state.get("user"), "DELETE", "PELANGGAN",
                                      id_referensi=idx,
                                      detail=f"nama={info['nama_pelanggan']}; hp={info['no_hp']}")
                                flash("✅ Pelanggan berhasil dihapus.")
                                st.rerun()
                        except sqlite3.IntegrityError as e:
                            audit(st.session_state.get("user"), "GAGAL_DELETE", "PELANGGAN",
                                  id_referensi=idx, detail=f"alasan={pesan_database(e)}")
                            st.error(f"❌ Gagal menghapus: {pesan_database(e)}")

    # ------------------------------------------------------------ riwayat
    with tab_riwayat:
        st.markdown(
            '<div class="section-title"><span class="bar"></span>Riwayat Transaksi Pelanggan</div>',
            unsafe_allow_html=True,
        )
        semua = database.daftar_pelanggan()
        if not semua:
            st.info("Belum ada pelanggan.")
        else:
            peta_pel_riwayat = {d["id_pelanggan"]: f'{d["nama_pelanggan"]} · {d["no_hp"]}' for d in semua}
            idx = st.selectbox("Pilih pelanggan", list(peta_pel_riwayat), format_func=lambda i: peta_pel_riwayat[i], key="riwayat_pelanggan_pilih")
            riwayat = database.riwayat_pelanggan(
                idx,
                id_user=(
                    st.session_state["user"]["id_user"]
                    if peran_sekarang() == KASIR
                    else None
                ),
            )
            if riwayat:
                df = pd.DataFrame(riwayat).rename(
                    columns={
                        "kode_nota": "Kode Nota",
                        "tanggal": "Tanggal",
                        "nama_kasir": "Kasir",
                        "total": "Total",
                        "total_berat": "Total Qty",
                        "jumlah_item": "Jumlah Item",
                        "status": "Status",
                        "alasan_batal": "Alasan Pembatalan",
                        "dibatalkan_pada": "Dibatalkan Pada",
                        "nama_pembatal": "Dibatalkan Oleh",
                    }
                )
                df["Total"] = df["Total"].apply(rupiah)
                aktif = [r for r in riwayat if r["status"] == "aktif"]
                m1, m2, m3 = st.columns(3)
                m1.metric("Jumlah Nota Aktif", len(aktif), border=True)
                m2.metric("Total Qty Aktif", f"{sum(r['total_berat'] for r in aktif):g}", border=True)
                m3.metric("Total Belanja Aktif", rupiah(sum(r["total"] for r in aktif)), border=True)
                st.markdown("")
                st.dataframe(
                    df[[
                        "Kode Nota", "Tanggal", "Kasir", "Jumlah Item", "Total Qty",
                        "Total", "Status", "Dibatalkan Oleh", "Dibatalkan Pada",
                        "Alasan Pembatalan",
                    ]],
                    hide_index=True,
                    width="stretch",
                )

                # Koreksi nota adalah kewenangan Manager (bukan transaksi baru).
                if boleh(peran_sekarang(), "batalkan_nota") and aktif:
                    st.markdown("")
                    with st.expander("🚫 Batalkan / koreksi nota"):
                        kode_batal = st.selectbox(
                            "Pilih nota yang akan dibatalkan",
                            [r["kode_nota"] for r in aktif],
                            key=f"batal_riwayat_{idx}",
                        )
                        st.warning(
                            f"Nota **{kode_batal}** akan ditandai dibatalkan. "
                            "Nota dan rinciannya tetap tersimpan untuk audit."
                        )
                        alasan = st.text_input(
                            "Alasan pembatalan (wajib)", key=f"alasan_riwayat_{idx}"
                        )
                        konfirmasi = st.checkbox(
                            "Saya yakin ingin membatalkan nota ini",
                            key=f"yakin_riwayat_{idx}",
                        )
                        if st.button("🗑️ Batalkan Nota", type="primary", key=f"btn_batal_{idx}"):
                            if not konfirmasi:
                                st.error("Centang kotak konfirmasi terlebih dahulu.")
                            elif not alasan.strip():
                                st.error("Masukkan alasan pembatalan.")
                            else:
                                try:
                                    database.batalkan_transaksi(
                                        kode_batal, alasan, st.session_state.get("user")
                                    )
                                    flash(f"✅ Nota **{kode_batal}** berhasil dibatalkan.")
                                    st.rerun()
                                except (ValueError, PermissionError, sqlite3.Error) as e:
                                    audit(
                                        st.session_state.get("user"), "GAGAL_BATAL",
                                        "TRANSAKSI", id_referensi=kode_batal,
                                        detail=f"alasan={e}",
                                    )
                                    st.error(f"❌ Gagal membatalkan nota: {e}")
            else:
                st.info("Pelanggan ini belum memiliki transaksi.")


# ------------------------------------------------ HALAMAN KATEGORI & LAYANAN

def halaman_kategori_layanan() -> None:
    if not butuh("kelola_barang"):
        return
    tampilkan_flash()
    st.markdown(
        """
        <div class="hero">
          <div class="hero-emoji">🧺</div>
          <div>
            <div class="hero-title">Kategori & Layanan</div>
            <div class="hero-desc">Master data jenis cucian beserta harga satuan per kilogram (kg) atau per satuan (pcs).</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_kat, tab_lay = st.tabs(["🗂️ Kategori Cucian", "🏷️ Layanan & Harga"])

    # ------------------------------------------------------------ kategori
    with tab_kat:
        st.markdown(
            '<div class="section-title"><span class="bar"></span>Kategori Cucian</div>',
            unsafe_allow_html=True,
        )
        data = database.daftar_kategori()
        if data:
            df = pd.DataFrame(data).rename(
                columns={
                    "id_kategori": "ID",
                    "nama_kategori": "Nama Kategori",
                    "keterangan": "Keterangan",
                    "jumlah_layanan": "Jumlah Layanan",
                }
            )
            st.dataframe(
                df[["ID", "Nama Kategori", "Keterangan", "Jumlah Layanan"]],
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("Belum ada kategori.")

        t_k1, t_k2, t_k3 = st.tabs(["➕ Tambah", "✏️ Ubah", "🗑️ Hapus"])

        with t_k1:
            with st.form("form_tambah_kategori", clear_on_submit=True, border=False):
                c1, c2 = st.columns(2)
                nama = c1.text_input("Nama Kategori *", placeholder="Contoh: Pakaian", key="tk_nama")
                ket = c2.text_input("Keterangan (opsional)", placeholder="Contoh: Cucian pakaian harian", key="tk_ket")
                st.markdown("")
                simpan = st.form_submit_button("💾 Simpan Kategori", type="primary")
            if simpan:
                if not nama.strip():
                    st.error("Nama kategori wajib diisi.")
                else:
                    try:
                        id_kat = database.tambah_kategori(nama, ket)
                        audit(st.session_state.get("user"), "CREATE", "KATEGORI",
                              id_referensi=id_kat, detail=f"nama={nama.strip()}")
                        flash(f"✅ Kategori **{nama.strip()}** berhasil disimpan.")
                        st.rerun()
                    except sqlite3.IntegrityError as e:
                        audit(st.session_state.get("user"), "GAGAL_CREATE", "KATEGORI",
                              detail=f"nama={nama.strip()}; alasan={pesan_database(e)}")
                        st.error(f"❌ Gagal menyimpan: {pesan_database(e)}")

        with t_k2:
            if not data:
                st.info("Belum ada kategori untuk diubah.")
            else:
                peta_kat_ubah = {d["id_kategori"]: d["nama_kategori"] for d in data}
                idx = st.selectbox("Pilih kategori", list(peta_kat_ubah), format_func=lambda i: peta_kat_ubah[i], key="ubah_kat_pilih")
                lama = database.kategori_ber_id(idx)
                with st.form("form_ubah_kategori", border=False):
                    c1, c2 = st.columns(2)
                    nama = c1.text_input("Nama Kategori *", value=lama["nama_kategori"], key=f"uk_nama_{idx}")
                    ket = c2.text_input("Keterangan", value=lama["keterangan"] or "", key=f"uk_ket_{idx}")
                    st.markdown("")
                    simpan = st.form_submit_button("💾 Simpan Perubahan", type="primary")
                if simpan:
                    if not nama.strip():
                        st.error("Nama kategori wajib diisi.")
                    else:
                        try:
                            database.ubah_kategori(idx, nama, ket)
                            audit(st.session_state.get("user"), "UPDATE", "KATEGORI",
                                  id_referensi=idx, detail=f"nama={nama.strip()}")
                            flash("✅ Kategori berhasil diperbarui.")
                            st.rerun()
                        except sqlite3.IntegrityError as e:
                            audit(st.session_state.get("user"), "GAGAL_UPDATE", "KATEGORI",
                                  id_referensi=idx, detail=f"alasan={pesan_database(e)}")
                            st.error(f"❌ Gagal memperbarui: {pesan_database(e)}")

        with t_k3:
            st.warning("Kategori yang masih memiliki layanan **tidak bisa dihapus** (ON DELETE RESTRICT).")
            if not data:
                st.info("Belum ada kategori untuk dihapus.")
            else:
                peta_kat_hapus = {d["id_kategori"]: d["nama_kategori"] for d in data}
                idx = st.selectbox("Pilih kategori", list(peta_kat_hapus), format_func=lambda i: peta_kat_hapus[i], key="hapus_kat_pilih")
                yakin = st.checkbox("Ya, saya yakin ingin menghapus kategori ini")
                if st.button("🗑️ Hapus Kategori", type="primary"):
                    if not yakin:
                        st.error("Centang kotak konfirmasi terlebih dahulu.")
                    else:
                        try:
                            if database.hapus_kategori(idx):
                                audit(st.session_state.get("user"), "DELETE", "KATEGORI",
                                      id_referensi=idx,
                                      detail=f"nama={peta_kat_hapus[idx]}")
                                flash("✅ Kategori berhasil dihapus.")
                                st.rerun()
                        except sqlite3.IntegrityError as e:
                            audit(st.session_state.get("user"), "GAGAL_DELETE", "KATEGORI",
                                  id_referensi=idx, detail=f"alasan={pesan_database(e)}")
                            st.error(f"❌ Gagal menghapus: {pesan_database(e)}")

    # ------------------------------------------------------------ layanan
    with tab_lay:
        st.markdown(
            '<div class="section-title"><span class="bar"></span>Daftar Layanan & Harga</div>',
            unsafe_allow_html=True,
        )
        data = database.daftar_layanan()
        if data:
            df = pd.DataFrame(data).rename(
                columns={
                    "id_layanan": "ID",
                    "kode_layanan": "Kode",
                    "nama_layanan": "Nama Layanan",
                    "nama_kategori": "Kategori",
                    "satuan": "Satuan",
                    "tarif_per_kg": "Harga Satuan",
                    "aktif": "Status",
                }
            )
            df["Harga Satuan"] = df["Harga Satuan"].apply(rupiah)
            df["Status"] = df["Status"].map(lambda v: "🟢 Aktif" if v == 1 else "⚪ Nonaktif")
            st.dataframe(
                df[["ID", "Kode", "Nama Layanan", "Kategori", "Satuan", "Harga Satuan", "Status"]],
                hide_index=True,
                width="stretch",
            )
            st.caption("💡 Perubahan harga hanya berlaku untuk nota baru. Nota lama memakai harga saat nota dibuat.")
        else:
            st.info("Belum ada layanan.")

        kategori_tersedia = database.daftar_kategori()
        t_l1, t_l2, t_l3 = st.tabs(["➕ Tambah", "✏️ Ubah", "🗑️ Hapus / Nonaktifkan"])

        with t_l1:
            if not kategori_tersedia:
                st.info("Tambahkan kategori terlebih dahulu.")
            else:
                peta_kat_tambah = {d["id_kategori"]: d["nama_kategori"] for d in kategori_tersedia}
                with st.form("form_tambah_layanan", clear_on_submit=True, border=False):
                    c1, c2, c3 = st.columns(3)
                    kode = c1.text_input("Kode Layanan *", placeholder="LYN13-PAK", key="tl_kode")
                    nama = c2.text_input("Nama Layanan *", placeholder="Cuci Sepatu Reguler", key="tl_nama")
                    id_kat = c3.selectbox("Kategori *", list(peta_kat_tambah), format_func=lambda i: peta_kat_tambah[i], key="tl_kategori")
                    c4, c5 = st.columns([1, 2])
                    satuan_default = satuan_bawaan(peta_kat_tambah[id_kat])
                    c4.text_input(
                        "Satuan (otomatis)",
                        value=satuan_default,
                        disabled=True,
                        key="tl_satuan",
                        help="Kategori Boneka & Sprei otomatis per satuan (pcs); lainnya per kilogram (kg).",
                    )
                    tarif = c5.number_input("Harga Satuan (Rp) *", min_value=0, step=500, value=7000, key="tl_tarif")
                    st.markdown("")
                    simpan = st.form_submit_button("💾 Simpan Layanan", type="primary")
                if simpan:
                    if not kode.strip() or not nama.strip():
                        st.error("Kode dan nama layanan wajib diisi.")
                    else:
                        # Satuan selalu mengikuti kategori: Boneka & Sprei = pcs.
                        satuan_final = satuan_bawaan(peta_kat_tambah[id_kat])
                        try:
                            id_lay = database.tambah_layanan(kode, nama, satuan_final, int(tarif), id_kat)
                            audit(st.session_state.get("user"), "CREATE", "LAYANAN",
                                  id_referensi=id_lay,
                                  detail=f"kode={kode.strip().upper()}; nama={nama.strip()}; tarif={int(tarif)}")
                            flash(f"✅ Layanan **{nama.strip()}** berhasil disimpan.")
                            st.rerun()
                        except sqlite3.IntegrityError as e:
                            audit(st.session_state.get("user"), "GAGAL_CREATE", "LAYANAN",
                                  detail=f"kode={kode.strip().upper()}; alasan={pesan_database(e)}")
                            st.error(f"❌ Gagal menyimpan: {pesan_database(e)}")

        with t_l2:
            if not data:
                st.info("Belum ada layanan untuk diubah.")
            else:
                peta_lay_ubah = {d["id_layanan"]: f'{d["kode_layanan"]} · {d["nama_layanan"]} ({d["nama_kategori"]})' for d in data}
                idx = st.selectbox("Pilih layanan", list(peta_lay_ubah), format_func=lambda i: peta_lay_ubah[i], key="ubah_lay_pilih")
                lama = database.layanan_ber_id(idx)
                peta_kat_ubah_lay = {d["id_kategori"]: d["nama_kategori"] for d in kategori_tersedia}
                with st.form("form_ubah_layanan", border=False):
                    c1, c2, c3 = st.columns(3)
                    kode = c1.text_input("Kode Layanan *", value=lama["kode_layanan"], key=f"ul_kode_{idx}")
                    nama = c2.text_input("Nama Layanan *", value=lama["nama_layanan"], key=f"ul_nama_{idx}")
                    id_kat = c3.selectbox(
                        "Kategori *", list(peta_kat_ubah_lay),
                        index=list(peta_kat_ubah_lay).index(lama["id_kategori"]) if lama["id_kategori"] in peta_kat_ubah_lay else 0,
                        format_func=lambda i: peta_kat_ubah_lay[i],
                        key=f"ul_kategori_{idx}",
                    )
                    c4, c5 = st.columns([1, 2])
                    satuan_default = satuan_bawaan(peta_kat_ubah_lay[id_kat])
                    c4.text_input(
                        "Satuan (otomatis)",
                        value=satuan_default,
                        disabled=True,
                        key=f"ul_satuan_{idx}",
                        help="Kategori Boneka & Sprei otomatis per satuan (pcs); lainnya per kilogram (kg).",
                    )
                    tarif = c5.number_input("Harga Satuan (Rp) *", min_value=0, step=500, value=int(lama["tarif_per_kg"]), key=f"ul_tarif_{idx}")
                    st.markdown("")
                    simpan = st.form_submit_button("💾 Simpan Perubahan", type="primary")
                if simpan:
                    if not kode.strip() or not nama.strip():
                        st.error("Kode dan nama layanan wajib diisi.")
                    else:
                        # Satuan selalu mengikuti kategori: Boneka & Sprei = pcs.
                        satuan_final = satuan_bawaan(peta_kat_ubah_lay[id_kat])
                        try:
                            database.ubah_layanan(idx, kode, nama, satuan_final, int(tarif), id_kat)
                            audit(st.session_state.get("user"), "UPDATE", "LAYANAN",
                                  id_referensi=idx,
                                  detail=f"kode={kode.strip().upper()}; nama={nama.strip()}; tarif={int(tarif)}")
                            flash("✅ Layanan berhasil diperbarui.")
                            st.rerun()
                        except sqlite3.IntegrityError as e:
                            audit(st.session_state.get("user"), "GAGAL_UPDATE", "LAYANAN",
                                  id_referensi=idx, detail=f"alasan={pesan_database(e)}")
                            st.error(f"❌ Gagal memperbarui: {pesan_database(e)}")

        with t_l3:
            st.warning("Layanan yang sudah dipakai nota lama **tidak bisa dihapus**. Gunakan status **Nonaktif** untuk "
                       "menghentikan layanan tanpa merusak riwayat.")
            if not data:
                st.info("Belum ada layanan.")
            else:
                peta_lay_hapus = {d["id_layanan"]: f'{d["kode_layanan"]} · {d["nama_layanan"]} ({d["nama_kategori"]})' for d in data}
                idx = st.selectbox("Pilih layanan", list(peta_lay_hapus), format_func=lambda i: peta_lay_hapus[i], key="hapus_lay_pilih")
                info = database.layanan_ber_id(idx)
                c1, c2 = st.columns(2)
                status = c1.radio(
                    "Status layanan",
                    ["🟢 Aktif", "⚪ Nonaktif"],
                    index=0 if info["aktif"] == 1 else 1,
                    horizontal=True,
                    key=f"status_lay_{idx}",
                )
                yakin = c2.checkbox("Ya, saya yakin ingin menghapus layanan ini", key=f"yakin_lay_{idx}")
                if st.button("🗑️ Hapus Layanan", type="primary"):
                    if not yakin:
                        st.error("Centang kotak konfirmasi terlebih dahulu.")
                    else:
                        try:
                            if database.hapus_layanan(idx):
                                audit(st.session_state.get("user"), "DELETE", "LAYANAN",
                                      id_referensi=idx,
                                      detail=f"kode={info['kode_layanan']}; nama={info['nama_layanan']}")
                                flash("✅ Layanan berhasil dihapus.")
                                st.rerun()
                        except sqlite3.IntegrityError as e:
                            audit(st.session_state.get("user"), "GAGAL_DELETE", "LAYANAN",
                                  id_referensi=idx, detail=f"alasan={pesan_database(e)}")
                            st.error(f"❌ Gagal menghapus: {pesan_database(e)}")
                if st.button("💾 Simpan Status", width="stretch"):
                    baru = 1 if status.startswith("🟢") else 0
                    database.set_aktif_layanan(idx, bool(baru))
                    audit(st.session_state.get("user"),
                          "AKTIFKAN" if baru else "NONAKTIFKAN", "LAYANAN",
                          id_referensi=idx,
                          detail=f"kode={info['kode_layanan']}; nama={info['nama_layanan']}")
                    flash(f"✅ Status layanan diubah menjadi **{status}**.")
                    st.rerun()


# --------------------------------------------------------------------- KASIR

def tampilkan_nota(kode_nota: str) -> None:
    """Menampilkan struk nota lengkap beserta total yang dihitung dinamis."""
    info = database.info_nota(kode_nota)
    if not info:
        return
    rincian = database.rincian_nota(kode_nota)
    total = sum(r["subtotal"] for r in rincian)
    total_berat = sum(r["berat"] for r in rincian)
    satuan_nota = sorted({r["satuan"] for r in rincian})
    qty_nota = f"{total_berat:g} {escape(satuan_nota[0])}" if len(satuan_nota) == 1 else f"{total_berat:g}"

    baris = "".join(
        f"""
        <tr>
          <td style="padding:6px 10px 6px 0">{escape(r['nama_kategori'])}</td>
          <td style="padding:6px 10px 6px 0">{escape(r['nama_layanan'])}</td>
          <td style="padding:6px 10px 6px 0;text-align:right">{r['berat']:g} {escape(r['satuan'])}</td>
          <td style="padding:6px 10px 6px 0;text-align:right">{rupiah(r['harga_satuan'])}</td>
          <td style="padding:6px 0;text-align:right;font-weight:700">{rupiah(r['subtotal'])}</td>
        </tr>"""
        for r in rincian
    )

    st.markdown(
        f"""
        <div class="nota">
          <div class="nota-head">
            <div>
              <div class="nota-kode">🧾 NOTA {escape(info['kode_nota'])}</div>
              <div class="nota-meta">
                Tanggal &nbsp;: {escape(info['tanggal'])}<br>
                Pelanggan : {escape(info['nama_pelanggan'])} ({escape(info['no_hp'])})<br>
                Kasir &nbsp;&nbsp;&nbsp;: {escape(info['nama_kasir'])} (@{escape(info['username_kasir'])})<br>
                Alamat &nbsp;&nbsp;&nbsp;: {escape(info['alamat'])}
              </div>
            </div>
            <div style="text-align:right">
              <div class="nota-total">{rupiah(total)}</div>
              <div class="nota-meta">{qty_nota} · {len(rincian)} item</div>
            </div>
          </div>
          <table style="width:100%;border-collapse:collapse;font-size:.87rem;color:#0F172A">
            <thead>
              <tr style="text-align:left;color:#64748B;font-size:.76rem;text-transform:uppercase;letter-spacing:.04em">
                <th style="padding:4px 10px 8px 0">Kategori</th>
                <th style="padding:4px 10px 8px 0">Layanan</th>
                <th style="padding:4px 10px 8px 0;text-align:right">Qty</th>
                <th style="padding:4px 10px 8px 0;text-align:right">Harga</th>
                <th style="padding:4px 0 8px 0;text-align:right">Subtotal</th>
              </tr>
            </thead>
            <tbody>{baris}</tbody>
          </table>
          <div class="nota-kaki">
            ULTRA LAUNDRY · Sistem Administrasi Transaksi ·<br>
            Simpan nota ini sebagai bukti pembayaran — terima kasih sudah laundry di Ultra Laundry! 🧺
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if info["status"] == "dibatalkan":
        st.error(
            f"NOTA DIBATALKAN oleh {info['nama_pembatal'] or 'akun yang tidak diketahui'} "
            f"pada {info['dibatalkan_pada'] or 'waktu tidak tercatat'}. "
            f"Alasan: {info['alasan_batal']}"
        )


def halaman_kasir() -> None:
    # Dasbor kasir hanya untuk peran Kasir (transaksi + nota).
    if not butuh("catat_nota"):
        return
    tampilkan_flash()
    user = st.session_state["user"]
    st.markdown(
        """
        <div class="hero">
          <div class="hero-emoji">🛒</div>
          <div>
            <div class="hero-title">Kasir — Transaksi Baru</div>
            <div class="hero-desc">Pilih pelanggan, pilih layanan, tentukan jumlah/berat, lalu simpan nota.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "keranjang" not in st.session_state:
        bersihkan_keranjang()

    tab_kasir, tab_riwayat = st.tabs(["🛒 Nota Baru", "🧾 Riwayat Transaksi"])

    # -------------------------------------------------------------- kasir
    if tab_kasir is not None:
        with tab_kasir:
            # Kasir boleh mendaftarkan pelanggan baru langsung dari sini agar
            # nota pertama seorang pelanggan tetap bisa diproses.
            with st.expander("➕ Pelanggan baru belum terdaftar? Tambahkan di sini"):
                with st.form("form_pelanggan_kasir", clear_on_submit=True, border=False):
                    k1, k2 = st.columns(2)
                    nama_baru = k1.text_input(
                        "Nama Pelanggan *", placeholder="Contoh: Nadine Azzahra",
                        key="kasir_pel_nama",
                    )
                    hp_baru = k2.text_input(
                        "Nomor HP * (angka saja)", placeholder="Contoh: 081234567891",
                        key="kasir_pel_hp",
                    )
                    alamat_baru = st.text_input(
                        "Alamat *", placeholder="Contoh: Jl. Banjarsari Selatan No. 12",
                        key="kasir_pel_alamat",
                    )
                    simpan_pelanggan = st.form_submit_button(
                        "💾 Simpan Pelanggan", type="primary"
                    )
                if simpan_pelanggan:
                    hp_bersih = hp_baru.strip()
                    if not nama_baru.strip() or not hp_bersih or not alamat_baru.strip():
                        st.error("Nama, nomor HP, dan alamat wajib diisi.")
                    elif not hp_bersih.isdigit() or not 10 <= len(hp_bersih) <= 14:
                        st.error("Nomor HP harus berupa angka dan terdiri dari 10 sampai 14 digit.")
                    else:
                        try:
                            id_pel = database.tambah_pelanggan(
                                nama_baru, hp_bersih, alamat_baru
                            )
                            audit(
                                user, "CREATE", "PELANGGAN",
                                id_referensi=id_pel,
                                detail=f"nama={nama_baru.strip()}; hp={hp_bersih}",
                            )
                            flash(f"✅ Pelanggan **{nama_baru.strip()}** berhasil disimpan.")
                            st.rerun()
                        except sqlite3.IntegrityError as e:
                            audit(
                                user, "GAGAL_CREATE", "PELANGGAN",
                                detail=f"nama={nama_baru.strip()}; alasan={pesan_database(e)}",
                            )
                            st.error(f"❌ Gagal menyimpan: {pesan_database(e)}")

            pelanggan = database.daftar_pelanggan()
            kategori = database.daftar_kategori()
            layanan = database.daftar_layanan_aktif()

            if not pelanggan:
                st.warning("⚠️ Belum ada pelanggan. Daftarkan pelanggan dulu di menu **Data Pelanggan**.")
                return
            if not kategori:
                st.warning("⚠️ Belum ada kategori. Tambahkan kategori dulu di menu **Kategori & Layanan**.")
                return
            if not layanan:
                st.warning("⚠️ Belum ada layanan aktif. Tambahkan layanan dulu di menu **Kategori & Layanan**.")
                return

            # -- Bagian 1: data nota
            st.markdown(
                '<div class="section-title"><span class="bar"></span>1️⃣ Data Nota</div>',
                unsafe_allow_html=True,
            )
            peta_pelanggan = {p["id_pelanggan"]: f'{p["nama_pelanggan"]} · {p["no_hp"]}' for p in pelanggan}
            p1, p2, p3 = st.columns([3, 2, 2])
            with p1:
                id_pelanggan = st.selectbox(
                    "Pelanggan *", list(peta_pelanggan), format_func=lambda i: peta_pelanggan[i]
                )
            with p2:
                tanggal = st.date_input("Tanggal *", value=date.today())
            with p3:
                kode_nota = st.text_input(
                    "Kode Nota Otomatis *",
                    value=database.kode_nota_berikutnya(user["id_user"]),
                    disabled=True,
                    help="Nomor nota dibuat otomatis dan berlanjut sesuai akun kasir.",
                )

            # -- Bagian 2: tambah cucian
            st.markdown(
                '<div class="section-title"><span class="bar"></span>2️⃣ Tambah Cucian ke Keranjang</div>',
                unsafe_allow_html=True,
            )
            peta_kategori = {k["id_kategori"]: k["nama_kategori"] for k in kategori}
            id_kategori = st.selectbox(
                "Kategori Cucian *", list(peta_kategori), format_func=lambda i: peta_kategori[i]
            )

            layanan_kategori = [l for l in layanan if l["id_kategori"] == id_kategori]
            if not layanan_kategori:
                st.warning(f"Tidak ada layanan aktif pada kategori **{peta_kategori[id_kategori]}**.")
            else:
                peta_layanan = {
                    l["id_layanan"]: f'{l["nama_layanan"]} — {rupiah(l["tarif_per_kg"])}/{l["satuan"]}'
                    for l in layanan_kategori
                }
                b1, b2, b3 = st.columns([3, 2, 1.6])
                meta_layanan = {l["id_layanan"]: l for l in layanan_kategori}
                with b1:
                    id_layanan = st.selectbox(
                        "Layanan *",
                        list(peta_layanan),
                        format_func=lambda i: peta_layanan[i],
                        key=f"kasir_layanan_{id_kategori}",
                    )
                with b2:
                    satuan_l = meta_layanan[id_layanan]["satuan"]
                    if satuan_l == "pcs":
                        berat = st.number_input(
                            "Jumlah (pcs) *", min_value=0.0, step=1.0, value=1.0,
                            format="%.0f", key=f"kasir_qty_{id_kategori}",
                        )
                    else:
                        berat = st.number_input(
                            "Berat (kg) *", min_value=0.0, step=0.5, value=1.0,
                            format="%.1f", key=f"kasir_qty_{id_kategori}",
                        )
                with b3:
                    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
                    tambah = st.button("➕ Tambah", type="primary", width="stretch")

                if tambah:
                    if berat <= 0:
                        st.error(f"❌ {label_qty(satuan_l)} harus lebih dari 0.")
                    else:
                        info_layanan = meta_layanan[id_layanan]
                        satuan = info_layanan["satuan"]
                        # Kombinasi kategori + layanan yang sama digabung jumlahnya.
                        for item in st.session_state.keranjang:
                            if item["id_layanan"] == id_layanan:
                                item["berat"] += float(berat)
                                flash(
                                    f"ℹ️ Layanan **{info_layanan['nama_layanan']}** digabung "
                                    f"menjadi {item['berat']:g} {satuan}.",
                                    "info",
                                )
                                break
                        else:
                            st.session_state.keranjang.append(
                                {
                                    "id_layanan": id_layanan,
                                    "nama_layanan": info_layanan["nama_layanan"],
                                    "kategori": peta_kategori[id_kategori],
                                    "satuan": satuan,
                                    "tarif": info_layanan["tarif_per_kg"],
                                    "berat": float(berat),
                                }
                            )
                            flash(
                                f"✅ **{info_layanan['nama_layanan']}** ({berat:g} {satuan}) "
                                "ditambahkan ke keranjang."
                            )
                        st.rerun()

            # -- Bagian 3: keranjang
            st.markdown(
                '<div class="section-title"><span class="bar"></span>3️⃣ Keranjang Nota</div>',
                unsafe_allow_html=True,
            )
            keranjang = st.session_state.keranjang

            if not keranjang:
                st.info("🛒 Keranjang masih kosong. Tambahkan jenis cucian terlebih dahulu.")
            else:
                total = sum(i["berat"] * i["tarif"] for i in keranjang)
                total_berat = sum(i["berat"] for i in keranjang)

                df = pd.DataFrame(keranjang).rename(
                    columns={
                        "kategori": "Kategori",
                        "nama_layanan": "Layanan",
                        "berat": "Qty",
                        "satuan": "Satuan",
                        "tarif": "Harga Satuan",
                    }
                )
                df["Qty"] = df["Qty"].astype(float)
                df["Harga Satuan"] = df["Harga Satuan"].apply(rupiah)
                df["Subtotal"] = [i["berat"] * i["tarif"] for i in keranjang]
                df["Subtotal"] = df["Subtotal"].apply(rupiah)

                st.dataframe(
                    df[["Kategori", "Layanan", "Qty", "Satuan", "Harga Satuan", "Subtotal"]],
                    hide_index=True,
                    width="stretch",
                    column_config={"Qty": st.column_config.NumberColumn(format="%.1f")},
                )

                satuan_keranjang = sorted({i["satuan"] for i in keranjang})
                s1, s2, s3 = st.columns([1, 1, 2])
                with s1:
                    if len(satuan_keranjang) == 1:
                        st.metric("Total Qty", f"{total_berat:g} {satuan_keranjang[0]}", border=True)
                    else:
                        st.metric("Total Qty", f"{total_berat:g}", border=True)
                with s2:
                    st.metric("Jumlah Item", len(keranjang), border=True)
                with s3:
                    st.markdown(
                        f"""
                        <div style="background:linear-gradient(120deg,#1D4ED8,#06B6D4);
                                    border-radius:16px;padding:1.05rem 1.3rem;color:#fff;
                                    display:flex;align-items:center;justify-content:space-between">
                          <div>
                            <div style="font-size:.76rem;letter-spacing:.06em;text-transform:uppercase;opacity:.85">
                              Total Tagihan</div>
                            <div style="font-size:1.05rem;font-weight:600">Qty × tarif saat nota dibuat</div>
                          </div>
                          <div style="font-size:1.85rem;font-weight:800">{rupiah(total)}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                st.markdown("")
                a1, a2, a3 = st.columns([1, 1, 2])
                with a1:
                    if st.button("🗑️ Kosongkan Keranjang", width="stretch"):
                        bersihkan_keranjang()
                        st.rerun()
                with a2:
                    if st.button("❌ Hapus Item Terakhir", width="stretch"):
                        if st.session_state.keranjang:
                            st.session_state.keranjang.pop()
                        st.rerun()
                with a3:
                    simpan = st.button("💾 SIMPAN NOTA", type="primary", width="stretch")

                if simpan:
                    if not kode_nota.strip():
                        st.error("❌ Kode nota wajib diisi.")
                    elif not st.session_state.keranjang:
                        st.error("❌ Nota wajib memuat minimal satu baris cucian.")
                    else:
                        try:
                            id_trx = database.simpan_transaksi(
                                kode_nota.strip().upper(),
                                tanggal.isoformat(),
                                id_pelanggan,
                                user["id_user"],
                                [
                                    {"id_layanan": i["id_layanan"], "berat": i["berat"]}
                                    for i in st.session_state.keranjang
                                ],
                            )
                            audit(user, "CREATE", "TRANSAKSI",
                                  id_referensi=id_trx,
                                  detail=f"kode={kode_nota.strip().upper()}; pelanggan={peta_pelanggan[id_pelanggan]}; item={len(st.session_state.keranjang)}")
                            bersihkan_keranjang()
                            st.session_state.nota_baru = kode_nota.strip().upper()
                            st.rerun()
                        except sqlite3.IntegrityError as e:
                            audit(user, "GAGAL_CREATE", "TRANSAKSI",
                                  detail=f"kode={kode_nota.strip().upper()}; alasan={pesan_database(e)}")
                            st.error(f"❌ Gagal menyimpan nota: {pesan_database(e)}")
                        except ValueError as e:
                            audit(user, "GAGAL_CREATE", "TRANSAKSI",
                                  detail=f"kode={kode_nota.strip().upper()}; alasan={e}")
                            st.error(f"❌ Gagal menyimpan nota: {e}")

            # -- notifikasi nota tersimpan (setelah rerun)
            nota_baru = st.session_state.pop("nota_baru", None)
            if nota_baru:
                st.success(f"✅ Nota **{nota_baru}** berhasil disimpan.")
                tampilkan_nota(nota_baru)
                st.download_button(
                    "⬇️ Unduh Nota (TXT)",
                    _nota_teks(nota_baru),
                    file_name=f"nota_{nota_baru}.txt",
                    mime="text/plain",
                )

    # ------------------------------------------------------------ riwayat
    with tab_riwayat:
        # Kasir hanya melihat nota yang dibuat dengan akunnya sendiri.
        lihat_semua = False
        judul = "Riwayat Nota Saya"
        st.markdown(
            f'<div class="section-title"><span class="bar"></span>{judul}</div>',
            unsafe_allow_html=True,
        )
        st.caption("Anda hanya dapat melihat transaksi yang dibuat dengan akun ini.")
        c1, c2 = st.columns([3, 2])
        with c1:
            cari = st.text_input(
                "🔍 Cari nota",
                key="cari_nota",
                placeholder="Kode nota, nama pelanggan, atau nama kasir",
            )
        id_pembuat = None
        if lihat_semua:
            semua_nota = database.daftar_nota()
            peta_pembuat = {
                n["id_user"]: f'{n["nama_kasir"]} (@{n["username_kasir"]})'
                for n in semua_nota
            }
            with c2:
                pilihan_pembuat = st.selectbox(
                    "Filter kasir",
                    [None, *peta_pembuat],
                    format_func=lambda i: "Semua kasir" if i is None else peta_pembuat[i],
                )
            id_pembuat = pilihan_pembuat

        nota = (
            database.daftar_nota(cari, id_pembuat=id_pembuat)
            if lihat_semua
            else database.daftar_nota(cari, id_user=user["id_user"])
        )
        if nota:
            df = pd.DataFrame(nota).rename(
                columns={
                    "id_transaksi": "ID",
                    "kode_nota": "Kode Nota",
                    "tanggal": "Tanggal",
                    "nama_pelanggan": "Pelanggan",
                    "no_hp": "No. HP",
                    "nama_kasir": "Kasir",
                    "total": "Total",
                    "total_berat": "Total Qty",
                    "jumlah_item": "Item",
                    "status": "Status",
                    "alasan_batal": "Alasan Pembatalan",
                    "nama_pembatal": "Dibatalkan Oleh",
                    "dibatalkan_pada": "Dibatalkan Pada",
                }
            )
            df["Total"] = df["Total"].apply(rupiah)
            kolom = [
                "ID", "Kode Nota", "Tanggal", "Pelanggan", "No. HP", "Kasir",
                "Item", "Total Qty", "Total", "Status", "Dibatalkan Oleh",
                "Dibatalkan Pada", "Alasan Pembatalan",
            ]
            st.dataframe(df[kolom], hide_index=True, width="stretch")
            pilihan = st.selectbox(
                "Lihat rincian nota",
                [n["kode_nota"] for n in nota],
                format_func=lambda k: f'{k} — {next(x["nama_pelanggan"] for x in nota if x["kode_nota"] == k)}',
            )
            tampilkan_nota(pilihan)

            # --- Pembatalan nota: kewenangan Manager saja ---
            if boleh(peran_sekarang(), "batalkan_nota"):
                info_pilihan = next((n for n in nota if n["kode_nota"] == pilihan), None)
                if info_pilihan and info_pilihan["status"] == "aktif":
                    with st.expander("🚫 Batalkan nota ini"):
                        st.warning(
                            f"Nota **{pilihan}** akan ditandai dibatalkan. "
                            "Nota dan rinciannya tetap tersimpan untuk audit."
                        )
                        alasan = st.text_input(
                            "Alasan pembatalan (wajib)", key=f"alasan_batal_{pilihan}"
                        )
                        konfirmasi = st.checkbox(
                            "Saya yakin ingin membatalkan nota ini",
                            key=f"yakin_batal_{pilihan}",
                        )
                        if st.button("🗑️ Batalkan Nota", type="primary"):
                            if not konfirmasi:
                                st.error("Centang kotak konfirmasi terlebih dahulu.")
                            elif not alasan.strip():
                                st.error("Masukkan alasan pembatalan.")
                            else:
                                try:
                                    database.batalkan_transaksi(
                                        pilihan, alasan, user
                                    )
                                    flash(f"✅ Nota **{pilihan}** berhasil dibatalkan.")
                                    st.rerun()
                                except (ValueError, PermissionError, sqlite3.Error) as e:
                                    audit(user, "GAGAL_BATAL", "TRANSAKSI",
                                          id_referensi=pilihan, detail=f"alasan={e}")
                                    st.error(f"❌ Gagal membatalkan nota: {e}")
            elif peran_sekarang() == KASIR:
                st.caption("🔒 Pembatalan nota adalah kewenangan Manager. Hubungi Manager bila ada nota keliru.")

            st.download_button(
                "⬇️ Unduh riwayat transaksi (CSV)",
                df[kolom].to_csv(index=False).encode("utf-8"),
                file_name="riwayat_transaksi.csv",
                mime="text/csv",
            )
        else:
            st.info("Belum ada transaksi yang cocok.")


def _nota_teks(kode_nota: str) -> str:
    """Mengubah struk nota menjadi teks biasa untuk diunduh."""
    info = database.info_nota(kode_nota)
    rincian = database.rincian_nota(kode_nota)
    total = sum(r["subtotal"] for r in rincian)
    garis = "=" * 58
    isi = [
        garis,
        "ULTRA LAUNDRY",
        "Sistem Administrasi Transaksi",
        garis,
        f"Kode Nota   : {info['kode_nota']}",
        f"Tanggal     : {info['tanggal']}",
        f"Pelanggan   : {info['nama_pelanggan']} ({info['no_hp']})",
        f"Kasir       : {info['nama_kasir']} (@{info['username_kasir']})",
        f"Status      : {info['status']}",
        f"Alamat      : {info['alamat']}",
        garis,
        f"{'Kategori':<12}{'Layanan':<22}{'Qty':>8}{'Subtotal':>14}",
        "-" * 58,
    ]
    for r in rincian:
        isi.append(
            f"{r['nama_kategori']:<12}{r['nama_layanan']:<22}"
            f"{r['berat']:g} {r['satuan']:<4}{rupiah(r['subtotal']):>14}"
        )
    isi += [
        "-" * 58,
        f"{'TOTAL':<42}{rupiah(total):>14}",
        garis,
        "Terima kasih sudah laundry di Ultra Laundry!",
    ]
    if info["status"] == "dibatalkan":
        isi.insert(9, f"Dibatalkan : {info['nama_pembatal'] or '-'} pada {info['dibatalkan_pada'] or '-'}")
        isi.insert(10, f"Alasan     : {info['alasan_batal']}")
    return "\n".join(isi)


def tampilkan_perbandingan_periode(
    mulai: date, sampai: date, terpilih: dict
) -> None:
    """Tampilkan perbandingan omzet dengan periode kalender sebelumnya."""
    pembanding_mulai, pembanding_sampai = laporan.rentang_pembanding(
        mulai.isoformat(), sampai.isoformat()
    )
    sebelumnya = laporan.omzet_rentang(pembanding_mulai, pembanding_sampai)
    st.caption(
        f"Pembanding setara: {date.fromisoformat(pembanding_mulai).strftime('%d %b %Y')} "
        f"– {date.fromisoformat(pembanding_sampai).strftime('%d %b %Y')}."
    )
    perubahan = terpilih["total_pendapatan"] - sebelumnya["total_pendapatan"]
    if sebelumnya["total_pendapatan"] == 0:
        st.info(
            "Omzet pada periode pembanding adalah Rp0; perubahan nominal ditampilkan, "
            "tetapi persentase tidak dihitung karena pembaginya nol."
        )
        st.metric("Perubahan Omzet", rupiah(perubahan), border=True)
        return

    persentase = perubahan / sebelumnya["total_pendapatan"] * 100
    st.metric(
        "Perubahan Omzet vs Pembanding",
        rupiah(perubahan),
        delta=f"{persentase:+.1f}%",
        border=True,
    )


# ------------------------------------------------------------------ LAPORAN

def halaman_laporan() -> None:
    if not butuh("dasbor_owner"):
        return
    tampilkan_flash()
    st.markdown(
        """
        <div class="hero">
          <div class="hero-emoji">📊</div>
          <div>
            <div class="hero-title">Laporan Operasional</div>
            <div class="hero-desc">Lihat indikator dan daftar transaksi berdasarkan periode yang dipilih.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    hari_ini = date.today()
    awal_db, akhir_db = laporan.rentang_tanggal_transaksi()
    if "laporan_range" not in st.session_state:
        st.session_state.laporan_range = (hari_ini - timedelta(days=29), hari_ini)

    with st.container(border=True):
        p1, p2, p3, p4 = st.columns(4)
        with p1:
            if st.button("7 Hari", key="lap_7", width="stretch"):
                st.session_state.laporan_range = (hari_ini - timedelta(days=6), hari_ini)
        with p2:
            if st.button("30 Hari", key="lap_30", width="stretch"):
                st.session_state.laporan_range = (hari_ini - timedelta(days=29), hari_ini)
        with p3:
            if st.button("Bulan Ini", key="lap_bulan", width="stretch"):
                st.session_state.laporan_range = (hari_ini.replace(day=1), hari_ini)
        with p4:
            if st.button("Semua Data", key="lap_semua", width="stretch"):
                if awal_db and akhir_db:
                    st.session_state.laporan_range = (
                        date.fromisoformat(awal_db), date.fromisoformat(akhir_db)
                    )

        rentang = st.date_input(
            "Pilih periode laporan", key="laporan_range", format="DD/MM/YYYY"
        )
        if isinstance(rentang, (tuple, list)):
            mulai, sampai = rentang[0], rentang[-1]
        else:
            mulai = sampai = rentang
        if mulai > sampai:
            mulai, sampai = sampai, mulai

    mulai_str, sampai_str = mulai.isoformat(), sampai.isoformat()
    ringkas = laporan.omzet_rentang(mulai_str, sampai_str)

    st.caption(
        f"Periode: **{mulai.strftime('%d %b %Y')}** – **{sampai.strftime('%d %b %Y')}**"
    )
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("💰 Total Omzet", rupiah(ringkas["total_pendapatan"]), border=True)
    m2.metric("🧾 Jumlah Nota", f"{ringkas['jumlah_transaksi']:,}".replace(",", "."), border=True)
    m3.metric("⚖️ Total Qty", f"{ringkas['total_berat']:g}", border=True)
    m4.metric("📊 Rata-rata / Nota", rupiah(ringkas["rata_rata_nota"]), border=True)
    tampilkan_perbandingan_periode(mulai, sampai, ringkas)

    st.markdown("")
    g1, g2 = st.columns([1, 1])
    with g1:
        with st.container(border=True):
            st.markdown("**Omzet Harian**")
            harian = laporan.pendapatan_per_hari_rentang(mulai_str, sampai_str)
            if harian:
                df = pd.DataFrame(harian).rename(
                    columns={"tanggal": "Tanggal", "total": "Pendapatan (Rp)"}
                )
                st.line_chart(
                    df.set_index("Tanggal")["Pendapatan (Rp)"], height=240, color="#2563EB"
                )
            else:
                st.info("Tidak ada data transaksi pada periode ini.")

    with g2:
        with st.container(border=True):
            st.markdown("**Pendapatan per Kategori**")
            per_kat = laporan.laporan_per_kategori_rentang(mulai_str, sampai_str)
            if per_kat:
                df = pd.DataFrame(per_kat).rename(
                    columns={
                        "nama_kategori": "Kategori",
                        "total": "Pendapatan (Rp)",
                        "berat": "Qty",
                    }
                )
                df["Pendapatan (Rp)"] = df["Pendapatan (Rp)"].astype(float)
                st.bar_chart(df.set_index("Kategori")["Pendapatan (Rp)"], height=240, color="#06B6D4")
            else:
                st.info("Belum ada transaksi per kategori.")

    st.markdown("")
    with st.container(border=True):
        st.markdown("**📋 Daftar Transaksi per Periode**")
        nota = database.daftar_nota(
            mulai=mulai_str, sampai=sampai_str, status="aktif"
        )
        if nota:
            df = pd.DataFrame(nota).rename(
                columns={
                    "kode_nota": "Kode Nota",
                    "tanggal": "Tanggal",
                    "nama_pelanggan": "Pelanggan",
                    "no_hp": "No. HP",
                    "nama_kasir": "Kasir",
                    "total": "Total",
                    "total_berat": "Qty",
                    "jumlah_item": "Item",
                    "status": "Status",
                    "alasan_batal": "Alasan Pembatalan",
                    "nama_pembatal": "Dibatalkan Oleh",
                    "dibatalkan_pada": "Dibatalkan Pada",
                }
            )
            df["Total"] = df["Total"].apply(rupiah)
            st.dataframe(
                df[[
                    "Kode Nota", "Tanggal", "Pelanggan", "No. HP", "Kasir",
                    "Item", "Qty", "Total", "Status",
                ]],
                hide_index=True,
                width="stretch",
            )
            st.download_button(
                "⬇️ Unduh laporan transaksi (CSV)",
                df.to_csv(index=False).encode("utf-8"),
                file_name=f"laporan_{mulai_str}_{sampai_str}.csv",
                mime="text/csv",
            )
        else:
            st.info("Tidak ada transaksi pada periode ini.")

    st.markdown("")
    with st.container(border=True):
        st.markdown("**🏷️ Performa Layanan per Periode**")
        per_lay = laporan.laporan_per_layanan_rentang(mulai_str, sampai_str)
        if per_lay:
            df = pd.DataFrame(per_lay).rename(
                columns={
                    "nama_layanan": "Layanan",
                    "nama_kategori": "Kategori",
                    "total": "Pendapatan (Rp)",
                    "berat": "Qty",
                    "jumlah_nota": "Nota",
                }
            )
            df["Pendapatan (Rp)"] = df["Pendapatan (Rp)"].astype(float)
            st.dataframe(
                df[["Layanan", "Kategori", "Qty", "Nota", "Pendapatan (Rp)"]],
                hide_index=True,
                width="stretch",
                column_config={
                    "Qty": st.column_config.NumberColumn(format="%.1f"),
                    "Pendapatan (Rp)": st.column_config.NumberColumn(format="Rp %.0f"),
                },
            )
        else:
            st.info("Belum ada layanan yang terjual pada periode ini.")


# --------------------------------------------------------------- JEJAK AUDIT

def halaman_audit() -> None:
    if not butuh("dasbor_owner"):
        return
    tampilkan_flash()
    st.markdown(
        """
        <div class="hero">
          <div class="hero-emoji">🔒</div>
          <div>
            <div class="hero-title">Jejak Audit</div>
            <div class="hero-desc">Catatan siapa yang membuat, mengubah, menghapus, atau membatalkan data.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    user = st.session_state["user"]
    if user["role"] != "owner":
        st.error("❌ Halaman ini hanya dapat diakses oleh Owner.")
        return

    ringkas = database.ringkasan_audit()
    c1, c2, c3 = st.columns(3)
    c1.metric("🔑 Total Login", ringkas["login"], border=True)
    c2.metric("🧾 Nota Dibuat", ringkas["transaksi"], border=True)
    c3.metric("🚫 Nota Dibatalkan", ringkas["pembatalan"], border=True)

    st.markdown("")
    st.markdown(
        '<div class="section-title"><span class="bar"></span>Filter & Daftar Audit</div>',
        unsafe_allow_html=True,
    )

    f1, f2, f3 = st.columns(3)
    with f1:
        filter_aksi = st.selectbox(
            "Filter aksi",
            ["Semua", "LOGIN", "LOGOUT", "CREATE", "UPDATE", "DELETE",
             "BATAL", "REGISTER", "UBAH_PASSWORD"],
            key="audit_aksi",
        )
    with f2:
        filter_entitas = st.selectbox(
            "Filter entitas",
            ["Semua", "AUTH", "USER", "PELANGGAN", "KATEGORI", "LAYANAN", "TRANSAKSI"],
            key="audit_entitas",
        )
    with f3:
        batas = st.number_input("Jumlah baris", min_value=10, max_value=1000, value=200, step=50)

    aksi = None if filter_aksi == "Semua" else filter_aksi
    entitas = None if filter_entitas == "Semua" else filter_entitas
    data = database.daftar_audit(batas=int(batas), aksi=aksi, entitas=entitas)

    if data:
        df = pd.DataFrame(data).rename(
            columns={
                "id_audit": "ID",
                "waktu": "Waktu",
                "username": "Pengguna",
                "aksi": "Aksi",
                "entitas": "Entitas",
                "id_referensi": "Referensi",
                "detail": "Detail",
            }
        )
        st.dataframe(
            df[["Waktu", "Pengguna", "Aksi", "Entitas", "Referensi", "Detail"]],
            hide_index=True,
            width="stretch",
        )
        st.download_button(
            "⬇️ Unduh jejak audit (CSV)",
            df.to_csv(index=False).encode("utf-8"),
            file_name="jejak_audit.csv",
            mime="text/csv",
        )
    else:
        st.info("Belum ada catatan audit untuk filter ini.")


# ------------------------------------------------------------------- routing

def halaman_kelola_akun() -> None:
    """Kelola akun pengguna — kewenangan Manager saja.

    Manager dapat menambah akun kasir/manager, menonaktifkan akun,
    mengganti peran, dan mereset sandi. Akun Owner tidak dapat diubah
    dari halaman ini agar pemilik usaha tidak bisa terkunci di luar.
    """
    if not butuh("kelola_akun"):
        return

    tampilkan_flash()
    st.markdown(
        """
        <div class="hero">
          <div class="hero-emoji">🔐</div>
          <div>
            <div class="hero-title">Kelola Akun</div>
            <div class="hero-desc">Atur akun kasir, manager, dan owner beserta hak aksesnya.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    akun = database.daftar_akun()
    saya = (st.session_state.get("user") or {}).get("id_user")

    # --- Ringkasan singkat -------------------------------------------------
    jumlah = {peran: 0 for peran in (KASIR, MANAGER, OWNER)}
    for a in akun:
        jumlah[a["role"]] = jumlah.get(a["role"], 0) + 1
    nonaktif = sum(1 for a in akun if not a["aktif"])

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Akun", len(akun))
    k2.metric("Kasir", jumlah[KASIR])
    k3.metric("Manager", jumlah[MANAGER])
    k4.metric("Nonaktif", nonaktif)

    st.markdown("")

    tab_daftar, tab_tambah, tab_ubah, tab_sandi = st.tabs(
        ["📋 Daftar Akun", "➕ Tambah Akun", "🔀 Peran & Status", "🔑 Reset Sandi"]
    )

    # --- Daftar ------------------------------------------------------------
    with tab_daftar:
        st.markdown("### Daftar Akun")
        if not akun:
            st.info("Belum ada akun terdaftar.")
        else:
            baris = []
            for a in akun:
                baris.append({
                    "Username": a["username"],
                    "Nama Lengkap": a["nama_lengkap"],
                    "Peran": LABEL_PERAN.get(a["role"], a["role"]),
                    "Status": "Aktif" if a["aktif"] else "Nonaktif",
                    "Jumlah Nota": a["jumlah_nota"],
                    "Terakhir Login": a["terakhir_login"] or "—",
                })
            st.dataframe(
                pd.DataFrame(baris),
                hide_index=True,
                width="stretch",
            )
            st.caption(
                "Jumlah nota dihitung dari transaksi yang dibuat akun tersebut. "
                "Akun dinonaktifkan agar riwayat transaksinya tetap utuh."
            )

    # --- Tambah ------------------------------------------------------------
    with tab_tambah:
        st.markdown("### Tambah Akun Baru")
        with st.form("form_tambah_akun", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                username_baru = st.text_input(
                    "Username", placeholder="mis. deyra",
                    help="3–30 karakter: huruf, angka, atau garis bawah.",
                )
                nama_baru = st.text_input("Nama Lengkap", placeholder="mis. Deyra Taftiar M. B")
            with c2:
                peran_baru = st.selectbox(
                    "Peran", [KASIR, MANAGER],
                    format_func=lambda p: LABEL_PERAN.get(p, p),
                    help="Akun Owner dibuat terpisah agar tidak bisa dikunci dari sini.",
                )
                sandi_baru = st.text_input("Sandi Awal", type="password")
                sandi_ulang = st.text_input("Ulangi Sandi", type="password")
            kirim = st.form_submit_button("💾 Simpan Akun", type="primary", width="stretch")

        if kirim:
            if not username_baru.strip() or not nama_baru.strip():
                st.error("Username dan nama lengkap wajib diisi.")
            elif len(sandi_baru) < 6:
                st.error("Sandi minimal 6 karakter.")
            elif sandi_baru != sandi_ulang:
                st.error("Sandi dan ulangan sandi tidak sama.")
            else:
                try:
                    id_baru = database.tambah_akun(
                        username_baru, nama_baru, sandi_baru, peran_baru
                    )
                except sqlite3.IntegrityError:
                    st.error(f"Username **{username_baru.strip().lower()}** sudah dipakai.")
                    audit(st.session_state.get("user"), "GAGAL_CREATE", "USER",
                          username_baru.strip().lower(), "username duplikat")
                except ValueError as exc:
                    st.error(str(exc))
                else:
                    audit(st.session_state.get("user"), "CREATE", "USER", str(id_baru),
                          f"akun {username_baru.strip().lower()} ({peran_baru})")
                    flash(
                        f"Akun **{username_baru.strip().lower()}** ({LABEL_PERAN[peran_baru]}) "
                        "berhasil dibuat."
                    )
                    st.rerun()

    # --- Ubah peran & status ----------------------------------------------
    # Akun owner dikunci: manager tidak boleh menurunkan/menaikkan owner.
    kelolaan = [a for a in akun if a["role"] != OWNER]

    with tab_ubah:
        st.markdown("### Ubah Peran & Status Akun")
        if not kelolaan:
            st.info("Belum ada akun kasir atau manager yang bisa diubah.")
        else:
            label_akun = {
                a["id_user"]: f"{a['nama_lengkap']} ({a['username']}) — {LABEL_PERAN.get(a['role'], a['role'])}"
                for a in kelolaan
            }
            id_pilih = st.selectbox(
                "Pilih akun",
                list(label_akun.keys()),
                format_func=lambda i: label_akun[i],
                key="akun_peran_pilih",
            )
            target = next(a for a in kelolaan if a["id_user"] == id_pilih)

            c1, c2 = st.columns(2)
            with c1:
                peran_pilih = st.selectbox(
                    "Peran baru", [KASIR, MANAGER],
                    index=0 if target["role"] == KASIR else 1,
                    format_func=lambda p: LABEL_PERAN.get(p, p),
                    key=f"peran_{id_pilih}",
                )
                simpan_peran = st.button(
                    "🔀 Simpan Peran", type="primary",
                    width="stretch", key=f"simpan_peran_{id_pilih}",
                )
            with c2:
                status_pilih = st.toggle(
                    "Akun aktif",
                    value=bool(target["aktif"]),
                    key=f"aktif_{id_pilih}",
                    help="Akun nonaktif tidak bisa login, tetapi riwayatnya tetap tersimpan.",
                    disabled=(id_pilih == saya),
                )
                simpan_status = st.button(
                    "💾 Simpan Status",
                    width="stretch", key=f"simpan_status_{id_pilih}",
                    disabled=(id_pilih == saya),
                )

            if simpan_peran:
                if peran_pilih == target["role"]:
                    st.info("Peran tidak berubah.")
                elif id_pilih == saya:
                    st.warning("Anda tidak dapat mengubah peran akun Anda sendiri.")
                else:
                    database.ubah_role_akun(id_pilih, peran_pilih)
                    audit(st.session_state.get("user"), "UPDATE", "USER", str(id_pilih),
                          f"peran {target['username']}: {target['role']} -> {peran_pilih}")
                    flash(
                        f"Peran **{target['username']}** kini **{LABEL_PERAN[peran_pilih]}**."
                    )
                    st.rerun()

            if simpan_status:
                database.set_aktif_akun(id_pilih, bool(status_pilih))
                audit(st.session_state.get("user"), "UPDATE", "USER", str(id_pilih),
                      f"status {target['username']}: {'aktif' if status_pilih else 'nonaktif'}")
                flash(
                    f"Akun **{target['username']}** "
                    f"{'diaktifkan' if status_pilih else 'dinonaktifkan'}."
                )
                st.rerun()

            st.caption(
                "🔒 Akun Owner tidak ditampilkan di sini — hanya pemilik usaha yang "
                "dapat mengubahnya, sehingga Manager tidak bisa mengunci Owner di luar sistem."
            )

    # --- Reset sandi -------------------------------------------------------
    with tab_sandi:
        st.markdown("### Reset Sandi Akun")
        st.caption("Gunakan bila pengguna lupa sandi. Sandi lama tidak perlu diketahui.")
        if not kelolaan:
            st.info("Belum ada akun yang bisa direset.")
            return

        label_sandi = {
            a["id_user"]: f"{a['nama_lengkap']} ({a['username']})"
            for a in kelolaan
        }
        with st.form("form_reset_sandi", clear_on_submit=True):
            id_reset = st.selectbox(
                "Pilih akun",
                list(label_sandi.keys()),
                format_func=lambda i: label_sandi[i],
            )
            c1, c2 = st.columns(2)
            with c1:
                sandi_reset = st.text_input("Sandi Baru", type="password")
            with c2:
                sandi_reset_ulang = st.text_input("Ulangi Sandi Baru", type="password")
            kirim_reset = st.form_submit_button(
                "🔑 Reset Sandi", type="primary", width="stretch"
            )

        if kirim_reset:
            if len(sandi_reset) < 6:
                st.error("Sandi minimal 6 karakter.")
            elif sandi_reset != sandi_reset_ulang:
                st.error("Sandi dan ulangan sandi tidak sama.")
            else:
                database.reset_password(id_reset, sandi_reset)
                nama_reset = label_sandi[id_reset]
                audit(st.session_state.get("user"), "UPDATE", "USER", str(id_reset),
                      f"reset sandi {nama_reset}")
                st.success(f"Sandi **{nama_reset}** berhasil direset.")


def halaman_panduan_akses() -> None:
    """Menampilkan matriks izin yang sama dengan materi multi-role."""
    if not butuh("dasbor_owner"):
        return

    st.markdown(
        """
        <div class="hero">
          <div class="hero-emoji">📘</div>
          <div>
            <div class="hero-title">Panduan Akses</div>
            <div class="hero-desc">Tabel hak akses pengguna Ultra Laundry untuk tiga peran.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    baris_html = []
    for tindakan, owner, manager, kasir in MATRIKS_IZIN:
        sel = "".join(
            '<td class="pusat"><span class="akses-pill {kelas}">{teks}</span></td>'.format(
                kelas="akses-boleh" if nilai else "akses-tidak",
                teks="Boleh" if nilai else "Tidak",
            )
            for nilai in (owner, manager, kasir)
        )
        baris_html.append(
            f'<tr><td class="tindakan">{escape(tindakan)}</td>{sel}</tr>'
        )

    st.markdown(
        '<div class="section-title"><span class="bar"></span>Tabel Hak Akses Pengguna</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="akses-wrap">
          <table class="akses-table">
            <thead>
              <tr>
                <th>Tindakan</th>
                <th>Owner</th>
                <th>Manager</th>
                <th>Kasir</th>
              </tr>
            </thead>
            <tbody>
              {''.join(baris_html)}
            </tbody>
          </table>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "Tiga peran memiliki tugas yang terpisah (separation of duties): tidak ada peran "
        "yang mewarisi izin peran lain. Owner membaca laporan, Manager mengelola data & akun, "
        "Kasir menjalankan transaksi."
    )

    st.markdown("")
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.markdown("**👑 Owner**")
            st.markdown(
                "Baca-saja: membuka beranda, laporan (termasuk unduh), dan jejak audit "
                "untuk mengambil keputusan. Tidak mencatat transaksi atau mengubah data bisnis."
            )
    with c2:
        with st.container(border=True):
            st.markdown("**🗂️ Manager**")
            st.markdown(
                "Menetapkan akun saat setup awal, mengelola data pelanggan, kategori & "
                "layanan/harga, serta mengoreksi (membatalkan) nota. Tidak menjalankan "
                "transaksi kasir dan tidak membuka laporan owner."
            )
    with c3:
        with st.container(border=True):
            st.markdown("**🧑‍💼 Kasir**")
            st.markdown(
                "Mengakses dasbor kasir: mencatat transaksi, mencetak/mengunduh nota, "
                "melihat riwayat nota sendiri, dan mendaftarkan pelanggan baru saat nota "
                "pertama. Tidak dapat membuka laporan, master data, atau akun."
            )


def main() -> None:
    db_baru = not database.PATH_DB.exists() or database.PATH_DB.stat().st_size == 0
    if db_baru:
        import seed_simulasi

        seed_simulasi.siapkan_database_baru(database.PATH_DB)
    else:
        database.inisialisasi()
    if "user" not in st.session_state:
        halaman_login()
        return
    menu = bangun_sidebar()

    if menu.startswith("👥"):
        halaman_pelanggan()
    elif menu.startswith("🛒"):
        halaman_kasir()
    elif menu.startswith("🏠") and butuh("dasbor_owner"):
        halaman_beranda()
    elif menu.startswith("📊") and butuh("dasbor_owner"):
        halaman_laporan()
    elif menu.startswith("🧺") and butuh("kelola_barang"):
        halaman_kategori_layanan()
    elif menu.startswith("🔐") and butuh("kelola_akun"):
        halaman_kelola_akun()
    elif menu.startswith("🔒") and butuh("dasbor_owner"):
        halaman_audit()
    elif menu.startswith("📘") and butuh("dasbor_owner"):
        halaman_panduan_akses()
    else:
        # Jaring pengaman: peran apa pun selalu punya menu yang sah.
        halaman_kasir()


if __name__ == "__main__":
    main()
