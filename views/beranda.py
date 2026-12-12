import streamlit as st

import core
import ui

info = core.load_info()
best = next(r for r in info["evaluation"]["summary"] if r["Model"] == info["model_name"])
acc, auc = best["Test Accuracy"], best["Test ROC-AUC"]
base_acc = next(r for r in info["evaluation"]["test_metrics"] if r["Model"].startswith("Majority"))["Accuracy"]

HERO_ART = """
<svg viewBox="0 0 460 300" aria-hidden="true" style="width:100%;max-width:440px;height:auto;">
<circle cx="350" cy="80" r="42" fill="#F5B66A"/>
<path d="M0 210 C 80 150, 160 170, 230 190 S 380 150, 460 170 V300 H0Z" fill="#B8DCCB"/>
<path d="M0 240 C 100 200, 200 230, 280 220 S 400 205, 460 215 V300 H0Z" fill="#8FC7B0"/>
<path d="M190 300 C 210 260, 250 235, 330 222 L 352 224 C 290 240, 262 265, 252 300Z" fill="#E9DFD0"/>
<path d="M232 300 C 245 270, 270 250, 326 232" stroke="#FBF8F2" stroke-width="3" stroke-dasharray="10 9" fill="none"/>
<g class="cp-car"><rect x="-28" y="-28" width="56" height="22" rx="9" fill="#E97942"/>
<rect x="-18" y="-38" width="32" height="14" rx="6" fill="#F0A07A"/><rect x="-12" y="-35" width="9" height="8" rx="2" fill="#FBF8F2" opacity=".8"/>
<rect x="0" y="-35" width="9" height="8" rx="2" fill="#FBF8F2" opacity=".8"/><circle cx="25" cy="-19" r="2.5" fill="#F5B66A"/>
<g class="cp-wheel"><circle cx="-15" cy="-5" r="6" fill="#263B39"/><circle cx="15" cy="-5" r="6" fill="#263B39"/></g></g>
<g transform="translate(70 70) rotate(-8)"><rect width="120" height="64" rx="14" fill="#FBF8F2" stroke="#147E78" stroke-width="2"/>
<circle cx="0" cy="32" r="9" fill="#DCEEE5"/><circle cx="120" cy="32" r="9" fill="#DCEEE5"/>
<path d="M40 8v48" stroke="#147E78" stroke-width="2" stroke-dasharray="4 4"/>
<text x="56" y="30" font-family="Plus Jakarta Sans, sans-serif" font-size="13" font-weight="700" fill="#147E78">72,8%</text>
<text x="56" y="47" font-family="Plus Jakarta Sans, sans-serif" font-size="10" fill="#4A5A57">diterima</text></g>
<circle cx="226" cy="58" r="10" fill="#8172D5" opacity="0.7"/><circle cx="408" cy="150" r="6" fill="#E97942" opacity="0.8"/>
</svg>
"""

ui.html(f"""
<div style="position:relative;overflow:hidden;border-radius:28px;padding:44px 44px 36px;
background:linear-gradient(135deg,#DCEEE5 0%,#FBF8F2 45%,#FBE3C8 100%);border:1px solid #E6DACB;
display:flex;flex-wrap:wrap;gap:24px;align-items:center;margin-bottom:16px;">
<div class="cp-blob" style="width:320px;height:320px;left:-80px;top:-120px;background:#B8DCCB;opacity:.7;"></div>
<div class="cp-blob" style="width:260px;height:260px;right:120px;bottom:-140px;background:#F5B66A;opacity:.55;filter:blur(70px);"></div>
<div style="position:relative;flex:1 1 380px;display:flex;flex-direction:column;gap:16px;">
<span style="align-self:flex-start;padding:6px 14px;border-radius:999px;background:#FFFFFF;border:1px solid #E6DACB;
font-size:0.82rem;font-weight:600;color:#147E78;">Model {info['model_name']} · akurasi {core.fmt_pct(acc, 2)}</span>
<div style="font-size:3rem;line-height:1.05;font-weight:800;letter-spacing:-1.5px;color:#263B39;">Tawarkan kupon yang paling mungkin diterima.</div>
<div style="font-size:1.05rem;line-height:1.6;color:#4A5A57;max-width:520px;">Coupora memprediksi apakah pengemudi akan
menerima kupon berdasarkan kondisi perjalanan, profil, dan kebiasaannya, lalu merekomendasikan jenis kupon
dengan peluang terbesar.</div></div>
<div style="position:relative;flex:1 1 320px;display:flex;justify-content:center;">{HERO_ART}</div></div>
""")

c1, c2, _ = st.columns([1.1, 1.3, 3])
with c1:
    st.page_link("views/prediksi.py", label="Mulai Prediksi", icon=":material/arrow_forward:")
with c2:
    st.page_link("views/rekomendasi.py", label="Lihat Rekomendasi", icon=":material/format_list_numbered:")
st.write("")

cols = st.columns(4)
cards = [
    ("Akurasi data uji", core.fmt_pct(acc, 2), f"{(acc - base_acc) * 100:.0f} poin di atas tebakan dasar", ui.TEAL, "#FFFFFF", "#E8F4F1"),
    ("ROC-AUC", core.fmt_num(auc), "Kemampuan membedakan kelas", ui.SAGE, ui.INK, "#2F4A46"),
    ("Skenario survei", f"{info['data_overview']['rows']:,}".replace(",", "."), "Data bersih untuk melatih model", ui.PEACH_LT, ui.INK, "#5A4330"),
    ("Jenis kupon", "5", "Bar, kopi, take away, 2 restoran", ui.LAV_LT, ui.INK, "#3F3770"),
]
for col, (lbl, val, cap, bg, fg, sub) in zip(cols, cards):
    with col:
        ui.html(ui.stat_card(lbl, val, cap, bg, fg, sub))

left, right = st.columns(2, gap="medium")
with left:
    steps = [
        ("1", ui.MINT, ui.TEAL, "Isi skenario perjalanan", "Tujuan, penumpang, waktu, cuaca, dan jenis kupon yang ingin ditawarkan."),
        ("2", ui.PEACH_LT, "#9A4A22", "Tambahkan kebiasaan pengguna",
         "Seberapa sering pengguna pergi ke bar, kedai kopi, dan restoran. Profil lain bisa diatur di pengaturan lanjutan."),
        ("3", ui.LAV_LT, "#5446A8", "Dapatkan prediksi dan rekomendasi",
         "Peluang kupon diterima, serta urutan lima jenis kupon dari yang paling mungkin diterima."),
    ]
    body = "".join(
        f'<div style="display:flex;gap:14px;align-items:flex-start;margin-top:16px;">'
        f'<span style="flex:none;width:36px;height:36px;border-radius:12px;background:{bg};color:{fg};font-weight:800;'
        f'display:flex;align-items:center;justify-content:center;">{n}</span>'
        f'<div><div style="font-weight:700;">{t}</div><div style="font-size:0.9rem;color:#5B6B68;line-height:1.5;">{d}</div></div></div>'
        for n, bg, fg, t, d in steps)
    ui.html(f'<div class="cp-card"><div style="font-size:1.2rem;font-weight:700;">Cara kerja Coupora</div>{body}</div>')

with right:
    rates = info["data_overview"]["accept_rate_by_coupon"]
    colors = {"Carry out & Take away": ui.TEAL, "Restaurant(<20)": "#3E9A8F", "Coffee House": ui.PEACH,
              "Restaurant(20-50)": ui.TERRA, "Bar": ui.LAV}
    bars = "".join(ui.bar_row(core.COUPON_LABELS[c], r, colors[c])
                   for c, r in sorted(rates.items(), key=lambda kv: -kv[1]))
    n_rows = f'{info["data_overview"]["rows"]:,}'.replace(",", ".")
    ui.html(f'<div class="cp-card"><div style="font-size:1.2rem;font-weight:700;">Tingkat penerimaan per jenis kupon</div>'
            f'<div style="font-size:0.82rem;color:#5B6B68;margin:4px 0 14px;">Dari {n_rows} skenario survei</div>{bars}</div>')

ui.html('<div class="note">Catatan: data berasal dari survei skenario (UCI In-Vehicle Coupon Recommendation). '
        'Prediksi menggambarkan penerimaan kupon pada skenario survei, bukan perilaku pembelian aktual.</div>')
