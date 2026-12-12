"""Tampilan Coupora: CSS, komponen HTML (kartu voucher, header, cincin peluang), dan gaya grafik."""
import base64
from html import escape
from pathlib import Path

import streamlit as st

TEAL, SAGE, TERRA, LAV, PEACH = "#147E78", "#B8DCCB", "#E97942", "#8172D5", "#F5B66A"
BEIGE, CREAM, INK, MUTED, LINE = "#F2E9DC", "#FBF8F2", "#263B39", "#5B6B68", "#E6DACB"
MINT, PEACH_LT, LAV_LT = "#DCEEE5", "#FBE3C8", "#E4E0F7"

LOGO_SVG = (
    '<svg width="44" height="44" viewBox="0 0 44 44" role="img" aria-label="Logo Coupora">'
    '<rect x="2" y="8" width="40" height="28" rx="9" fill="#147E78"/>'
    '<circle cx="2" cy="22" r="5" fill="#FBF8F2"/><circle cx="42" cy="22" r="5" fill="#FBF8F2"/>'
    '<path d="M17 14v16" stroke="#B8DCCB" stroke-width="2" stroke-dasharray="3 3"/>'
    '<circle cx="29" cy="22" r="6" fill="#E97942"/></svg>'
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html, body, .stApp, [class*="st-"], button, input, textarea, select { font-family: 'Plus Jakarta Sans', sans-serif !important; }
.material-symbols-rounded, [data-testid="stIconMaterial"] { font-family: 'Material Symbols Rounded' !important; }
.stApp { background: #F2E9DC; color: #263B39; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1200px; padding-top: 2.2rem; padding-bottom: 3rem; }
h1, h2, h3 { color: #263B39; letter-spacing: -0.5px; }
section[data-testid="stSidebar"] { background: #FBF8F2; border-right: 1px solid #E6DACB; }
section[data-testid="stSidebar"] [data-testid="stPageLink"] a { background: transparent; border-radius: 14px; padding: 0.6rem 0.85rem; }
section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { background: #F2E9DC; }
section[data-testid="stSidebar"] [data-testid="stPageLink"] a p, section[data-testid="stSidebar"] [data-testid="stPageLink"] a span { color: #263B39 !important; font-weight: 500; font-size: 0.95rem; }
section[data-testid="stSidebar"] [data-testid="stPageLink"] { margin: 0; }
.nav-active { display: flex; align-items: center; gap: 12px; padding: 0.65rem 0.85rem; margin: 2px 0 6px; border-radius: 14px; background: #147E78; color: #FFFFFF; font-weight: 600; font-size: 0.95rem; }
.stButton > button, [data-testid="stFormSubmitButton"] > button, [data-testid="stBaseButton-secondaryFormSubmit"], [data-testid="stBaseButton-primaryFormSubmit"] {
  background: #147E78; color: #FFFFFF; border: none; border-radius: 14px; font-weight: 700; padding: 0.7rem 1.2rem; }
.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover { background: #0E5E59; color: #FFFFFF; }
[data-testid="stForm"] { background: #FBF8F2; border: 1px solid #E6DACB; border-radius: 24px; padding: 1.4rem 1.5rem; }
[data-baseweb="select"] > div { border-radius: 12px !important; background: #FFFFFF !important; border-color: #D9CCBA !important; }
[data-testid="stExpander"] details { border-radius: 16px; background: #F2E9DC; border: none; }
[data-testid="stExpander"] summary { font-weight: 700; }
[data-testid="stWidgetLabel"] p { font-weight: 600; color: #4A5A57; font-size: 0.85rem; }
.stMain [data-testid="stPageLink"] a, [data-testid="stMain"] [data-testid="stPageLink"] a { background: #147E78; border-radius: 14px; padding: 0.6rem 1.1rem; }
.stMain [data-testid="stPageLink"] a p, .stMain [data-testid="stPageLink"] a span, [data-testid="stMain"] [data-testid="stPageLink"] a p, [data-testid="stMain"] [data-testid="stPageLink"] a span { color: #FFFFFF !important; font-weight: 700; }
/* Kartu grafik: memakai bingkai bawaan st.container(border=True) agar lebar grafik dihitung benar, lalu diwarnai */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [class*="st-key-card_"]),
[data-testid="stVerticalBlockBorderWrapper"]:has(> [class*="st-key-card_"]) {
  background: #FBF8F2; border: 1px solid #E6DACB !important; border-radius: 24px !important; padding: 0.4rem 0.6rem; }
.cp-card { background: #FBF8F2; border: 1px solid #E6DACB; border-radius: 24px; padding: 26px 28px; margin-bottom: 18px; }
.cp-head { position: relative; overflow: hidden; padding: 28px 32px; border-radius: 24px; border: 1px solid #E6DACB; margin-bottom: 22px; }
.cp-head h1 { position: relative; margin: 0; padding: 0; font-size: 2.1rem; font-weight: 800; }
.cp-head p { position: relative; margin: 8px 0 0; color: #4A5A57; font-size: 1rem; line-height: 1.6; max-width: 700px; }
.cp-blob { position: absolute; border-radius: 50%; filter: blur(60px); pointer-events: none; }
.cp-sec { display: flex; align-items: center; gap: 8px; font-weight: 700; font-size: 1rem; margin: 6px 0 2px; color: #263B39; }
.cp-sec span { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
.vch { --ny: 50%;
  -webkit-mask: radial-gradient(circle at 0 var(--ny), transparent 13px, #000 13.5px) left/51% 100% no-repeat, radial-gradient(circle at 100% var(--ny), transparent 13px, #000 13.5px) right/51% 100% no-repeat;
  mask: radial-gradient(circle at 0 var(--ny), transparent 13px, #000 13.5px) left/51% 100% no-repeat, radial-gradient(circle at 100% var(--ny), transparent 13px, #000 13.5px) right/51% 100% no-repeat; }
.tix { --nx: 87px;
  -webkit-mask: radial-gradient(circle at var(--nx) 0, transparent 11px, #000 11.5px) top/100% 51% no-repeat, radial-gradient(circle at var(--nx) 100%, transparent 11px, #000 11.5px) bottom/100% 51% no-repeat;
  mask: radial-gradient(circle at var(--nx) 0, transparent 11px, #000 11.5px) top/100% 51% no-repeat, radial-gradient(circle at var(--nx) 100%, transparent 11px, #000 11.5px) bottom/100% 51% no-repeat; }
.tear { border-top: 2px dashed rgba(38,59,57,.28); margin: 8px -12px; }
.perf { flex: none; align-self: stretch; border-left: 2px dashed rgba(38,59,57,.28); margin: -20px 0; }
.stat { padding: 22px 30px; border-radius: 22px; margin-bottom: 12px; }
.stat .lbl { font-size: 0.82rem; }
.stat .num { font-size: 2.2rem; font-weight: 800; letter-spacing: -1px; line-height: 1.25; }
.stat .cap { font-size: 0.78rem; }
.bar-track { height: 12px; border-radius: 99px; background: #EFE6D8; }
.bar-fill { height: 12px; border-radius: 99px; }
.chip { display: inline-block; padding: 6px 12px; margin: 0 6px 6px 0; border-radius: 999px; background: #FFFFFF; border: 1px solid #E6DACB; font-size: 0.82rem; font-weight: 500; }
.sb-credit { padding: 14px; border-radius: 16px; background: #F2E9DC; font-size: 0.75rem; line-height: 1.6; color: #4A5A57; }
.note { padding: 14px 18px; border-radius: 16px; background: #EFE6D8; font-size: 0.85rem; line-height: 1.6; color: #4A5A57; }
/* Animasi mobil di hero Beranda: melaju mengikuti tikungan jalan, mengecil menjauh, lalu muncul lagi */
.cp-car { transform-box: view-box; transform-origin: 0 0; transform: translate(259px,265px) rotate(-14deg) scale(.88);
  animation: cp-drive 7s ease-in-out infinite; }
@keyframes cp-drive {
  0%   { transform: translate(224px,322px) rotate(-24deg) scale(1.18); opacity: 1; }
  10%  { transform: translate(232px,300px) rotate(-23deg) scale(1.15); }
  22%  { transform: translate(239px,287px) rotate(-20deg) scale(1.06); }
  34%  { transform: translate(247px,275px) rotate(-17deg) scale(.97); }
  46%  { transform: translate(259px,265px) rotate(-14deg) scale(.88); }
  58%  { transform: translate(272px,255px) rotate(-11deg) scale(.79); }
  70%  { transform: translate(290px,246px) rotate(-9deg) scale(.70); }
  80%  { transform: translate(310px,237px) rotate(-7deg) scale(.61); opacity: 1; }
  88%  { transform: translate(326px,232px) rotate(-6deg) scale(.55); opacity: 0; }
  100% { transform: translate(326px,232px) rotate(-6deg) scale(.55); opacity: 0; }
}
@media (prefers-reduced-motion: reduce) { .cp-car { animation: none; } }
</style>
"""


def html(markup):
    """Render HTML. Baris dirapatkan agar Markdown tidak membacanya sebagai blok kode."""
    compact = " ".join(line.strip() for line in markup.strip().splitlines() if line.strip())
    st.markdown(compact, unsafe_allow_html=True)


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)


def sidebar_brand():
    with st.sidebar:
        html(f"""
        <div style="display:flex;align-items:center;gap:12px;margin:4px 0 8px;">{LOGO_SVG}
        <div style="display:flex;flex-direction:column;"><span style="font-size:1.35rem;font-weight:800;letter-spacing:-0.5px;color:#263B39;">Coupora</span>
        <span style="font-size:0.75rem;color:#5B6B68;">Prediksi cerdas penerimaan kupon</span></div></div>
        """)


NAV_ICONS = {
    "Beranda": '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',
    "Prediksi Kupon": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "Rekomendasi Kupon": '<path d="M4 7h16M4 12h11M4 17h7"/>',
    "Evaluasi Model": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "Tentang Data": '<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "Profil": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-7 8-7s8 3 8 7"/>',
}


def nav_active(title):
    icon = NAV_ICONS.get(title, "")
    html(f'<div class="nav-active"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
         f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{icon}</svg>{title}</div>')


def sidebar_credit():
    with st.sidebar:
        html("""
        <div class="sb-credit"><div style="font-weight:700;color:#263B39;">Nicole Livesta · 2455301148</div>
        <div>Pembelajaran Mesin</div><div>Dosen: Assad Hidayat, S.Kom., M.Kom.</div><div>Politeknik Caltex Riau</div></div>
        """)


def page_header(title, subtitle, colors=(MINT, CREAM, PEACH_LT), blob=PEACH):
    c1, c2, c3 = colors
    html(f"""
    <div class="cp-head" style="background:linear-gradient(120deg,{c1} 0%,{c2} 55%,{c3} 100%);">
    <div class="cp-blob" style="width:220px;height:220px;right:40px;top:-110px;background:{blob};opacity:.55;"></div>
    <h1>{title}</h1><p>{subtitle}</p></div>
    """)


def stat_card(label, value, caption, bg, fg=INK, sub=MUTED):
    """Kartu angka berbentuk voucher: lekukan kiri-kanan sejajar garis sobek."""
    return (f'<div class="vch stat" style="--ny:96px;background:{bg};color:{fg};">'
            f'<div class="lbl" style="color:{sub};">{label}</div><div class="num">{value}</div>'
            f'<div class="tear" style="border-top-color:{sub};opacity:.5;"></div>'
            f'<div class="cap" style="color:{sub};">{caption}</div></div>')


def ring(proba, size=190):
    r = 70
    circ = 2 * 3.14159 * r
    color = TEAL if proba >= 0.5 else TERRA
    pct = f"{proba * 100:.1f}".replace(".", ",") + "%"
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 190 190" role="img" aria-label="Peluang diterima {pct}">'
            f'<circle cx="95" cy="95" r="{r}" fill="none" stroke="#EFE6D8" stroke-width="18"/>'
            f'<circle cx="95" cy="95" r="{r}" fill="none" stroke="{color}" stroke-width="18" stroke-linecap="round" '
            f'stroke-dasharray="{proba * circ:.1f} {circ:.1f}" transform="rotate(-90 95 95)"/>'
            f'<text x="95" y="102" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="36" '
            f'font-weight="800" fill="{INK}">{pct}</text>'
            f'<text x="95" y="126" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="12" '
            f'fill="{MUTED}">ambang 50%</text></svg>')


def bar_row(name, pct_value, color, bold=False):
    w = max(min(pct_value * 100, 100), 0)
    txt = f"{pct_value * 100:.1f}".replace(".", ",") + "%"
    weight = 700 if bold else 600
    return (f'<div style="margin-bottom:12px;"><div style="display:flex;justify-content:space-between;'
            f'font-size:0.9rem;font-weight:{weight};"><span>{escape(name)}</span><span>{txt}</span></div>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{w:.1f}%;background:{color};"></div></div></div>')


def image_b64(path):
    return base64.b64encode(Path(path).read_bytes()).decode()


# --------------------------------------------------------------------------- grafik
def style_fig(fig, height=360):
    fig.update_layout(
        height=height, margin=dict(l=10, r=48, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif", color=INK, size=13),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        hoverlabel=dict(font_family="Plus Jakarta Sans, sans-serif"),
    )
    fig.update_xaxes(gridcolor="#E6DACB", zeroline=False, linecolor="#E6DACB")
    fig.update_yaxes(gridcolor="#E6DACB", zeroline=False, linecolor="#E6DACB")
    return fig


PLOTLY_CONFIG = {"displayModeBar": False}
