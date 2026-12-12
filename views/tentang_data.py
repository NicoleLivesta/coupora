import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import core
import ui

info = core.load_info()
ov = info["data_overview"]
n = lambda v: f"{v:,}".replace(",", ".")

ui.page_header("Tentang Data",
               "Sumber data, atribut yang dipakai model, dan cara data disiapkan sebelum pemodelan.",
               colors=(ui.PEACH_LT, ui.CREAM, ui.MINT), blob=ui.SAGE)

cols = st.columns(4)
cards = [
    ("Data asli", "12.684", "baris x 26 kolom", ui.TEAL, "#FFFFFF", "#E8F4F1"),
    ("Data bersih", n(ov["rows"]), "baris x 24 kolom", ui.SAGE, ui.INK, "#2F4A46"),
    ("Kupon diterima", core.fmt_pct(ov["accept_rate"]), "kelas cukup seimbang", ui.PEACH_LT, ui.INK, "#5A4330"),
    ("Atribut input", "23", "+1 fitur baru di pipeline", ui.LAV_LT, ui.INK, "#3F3770"),
]
for col, (lbl, val, cap, bg, fg, sub) in zip(cols, cards):
    with col:
        ui.html(ui.stat_card(lbl, val, cap, bg, fg, sub))

left, right = st.columns([1.1, 1], gap="medium")
with left:
    ui.html("""
    <div class="cp-card"><div style="font-size:1.15rem;font-weight:700;margin-bottom:10px;">Sumber dataset</div>
    <div style="font-size:0.92rem;line-height:1.7;color:#263B39;">
    <b>In-Vehicle Coupon Recommendation</b> dari UCI Machine Learning Repository. Data dikumpulkan lewat survei
    Amazon Mechanical Turk: responden membayangkan sedang mengemudi dalam suatu skenario, lalu menjawab apakah
    mereka akan menerima kupon yang ditawarkan. Satu baris adalah satu skenario penawaran kupon beserta jawabannya,
    bukan transaksi pembelian nyata.</div>
    <div style="margin-top:12px;font-size:0.85rem;"><a href="https://archive.ics.uci.edu/dataset/603/in+vehicle+coupon+recommendation"
    target="_blank">archive.ics.uci.edu/dataset/603</a></div></div>
    """)
    groups = [
        ("Kupon", "Jenis kupon, masa berlaku", ui.TERRA),
        ("Perjalanan", "Tujuan, penumpang, waktu, cuaca, suhu, jarak dan arah ke lokasi kupon", ui.TEAL),
        ("Profil pengguna", "Jenis kelamin, usia, status pernikahan, punya anak, pendidikan, pekerjaan, pendapatan", ui.PEACH),
        ("Kebiasaan", "Frekuensi per bulan ke bar, kedai kopi, take away, restoran hemat, restoran menengah", ui.LAV),
        ("Target", "Y = 1 jika kupon diterima, Y = 0 jika ditolak", "#263B39"),
    ]
    rows = "".join(
        f'<div style="display:grid;grid-template-columns:150px minmax(0,1fr);gap:12px;padding:10px 0;border-top:1px solid #E6DACB;'
        f'font-size:0.88rem;"><span style="display:flex;align-items:center;gap:8px;font-weight:700;">'
        f'<span style="width:10px;height:10px;border-radius:50%;background:{c};"></span>{g}</span><span>{d}</span></div>'
        for g, d, c in groups)
    ui.html(f'<div class="cp-card"><div style="font-size:1.15rem;font-weight:700;margin-bottom:8px;">Kelompok atribut</div>{rows}</div>')

with right:
    with st.container(border=True, key="card_tentang_data_1"):
        st.markdown("**Tingkat penerimaan per jenis kupon**")
        st.caption(f"Dari {n(ov['rows'])} skenario setelah cleaning")
        rates = pd.Series(ov["accept_rate_by_coupon"]).sort_values()
        colors = {"Carry out & Take away": ui.TEAL, "Restaurant(<20)": "#3E9A8F", "Coffee House": ui.PEACH,
                  "Restaurant(20-50)": ui.TERRA, "Bar": ui.LAV}
        fig = go.Figure(go.Bar(
            x=rates.values * 100, y=[core.COUPON_SHORT[c] for c in rates.index], orientation="h",
            marker=dict(color=[colors[c] for c in rates.index], cornerradius=8),
            text=[core.fmt_pct(v) for v in rates.values], textposition="outside",
            hovertemplate="%{y}: %{x:.1f}%<extra></extra>"))
        fig.add_vline(x=ov["accept_rate"] * 100, line_dash="dash", line_color="#B4532A")
        fig.update_xaxes(range=[0, 100], ticksuffix="%")
        st.plotly_chart(ui.style_fig(fig, 300), use_container_width=True, config=ui.PLOTLY_CONFIG)
        st.caption(f"Garis putus-putus: rata-rata seluruh kupon ({core.fmt_pct(ov['accept_rate'])}).")

    steps = [
        ("Cleaning", "Menghapus 74 baris duplikat, atribut car (99% kosong), dan atribut konstan toCoupon_GEQ5min."),
        ("Pembagian data", "Stratified 80:20 menjadi 10.088 data latih dan 2.522 data uji."),
        ("Imputasi", "792 sel kosong pada atribut kebiasaan diisi modus yang dipelajari dari data latih."),
        ("Fitur baru", "coupon_habit_level: frekuensi pengguna ke tempat yang sama dengan jenis kupon."),
        ("Encoding", "Ordinal Encoding untuk atribut berurutan, One-Hot Encoding untuk atribut nominal (67 fitur)."),
    ]
    items = "".join(f'<div style="padding:9px 0;border-top:1px solid #E6DACB;font-size:0.86rem;line-height:1.5;">'
                    f'<b>{t}</b> · {d}</div>' for t, d in steps)
    ui.html(f'<div class="cp-card"><div style="font-size:1.15rem;font-weight:700;margin-bottom:8px;">Persiapan data</div>{items}</div>')

ui.html('<div class="note">Keterbatasan: data survei memuat jawaban berbeda untuk skenario yang identik, sehingga '
        'sebagian keputusan tidak dapat diprediksi dari atribut yang tersedia. Pendapatan dalam dolar AS dan suhu dalam '
        'Fahrenheit mengikuti data asli.</div>')
