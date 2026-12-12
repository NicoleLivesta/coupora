from html import escape

import streamlit as st

import core
import ui

info = core.load_info()
rates = info["data_overview"]["accept_rate_by_coupon"]
threshold = info["threshold"]

ui.page_header("Prediksi Kupon",
               "Isi skenario penawaran kupon. Model menghitung peluang pengguna menerima kupon tersebut.")

left, right = st.columns([3, 2], gap="large")

with left:
    with st.form("form_prediksi", border=False):
        values = core.render_input_form("pred", include_coupon=True)
        submitted = st.form_submit_button("Prediksi Sekarang", use_container_width=True)
    if submitted:
        core.save_inputs(values)
        st.session_state["pred_done"] = True

with right:
    if not st.session_state.get("pred_done"):
        ui.html("""
        <div class="cp-card" style="text-align:center;background:linear-gradient(160deg,#FBF8F2 0%,#FBE3C8 100%);">
        <div style="font-size:1.1rem;font-weight:700;margin-bottom:6px;">Hasil prediksi muncul di sini</div>
        <div style="font-size:0.9rem;color:#5B6B68;line-height:1.6;">Isi form di sebelah kiri, lalu tekan
        <b>Prediksi Sekarang</b>. Isian yang belum diubah memakai nilai yang paling umum di data survei.</div></div>
        """)
    else:
        coupon = core.get_input("coupon")
        proba = float(core.predict_proba(core.build_row())[0])
        accepted = proba >= threshold
        verdict = "Kemungkinan DITERIMA" if accepted else "Kemungkinan DITOLAK"
        chip_bg, chip_fg = (ui.TEAL, "#FFFFFF") if accepted else (ui.TERRA, "#2A1408")
        side = "di atas" if accepted else "di bawah"
        ui.html(f"""
        <div class="vch" style="--ny:323px;padding:28px 32px;border-radius:24px;margin-bottom:16px;
        background:linear-gradient(160deg,#FBF8F2 0%,#FBE3C8 100%);border:1px solid #E6DACB;
        display:flex;flex-direction:column;align-items:center;gap:14px;text-align:center;">
        <span style="font-size:0.82rem;font-weight:600;color:#5B6B68;">Peluang kupon {core.COUPON_SHORT[coupon]} diterima</span>
        {ui.ring(proba)}
        <span style="padding:8px 18px;border-radius:999px;background:{chip_bg};color:{chip_fg};font-weight:800;">{verdict}</span>
        <div class="tear" style="align-self:stretch;margin:0 -10px;"></div>
        <div style="font-size:0.9rem;line-height:1.6;color:#4A5A57;">Peluangnya {side} ambang 50%. Rata-rata penerimaan
        kupon {core.COUPON_SHORT[coupon]} di data survei adalah {core.fmt_pct(rates[coupon])}.</div></div>
        """)

        ranking = core.rank_coupons()
        top = ranking.iloc[0]
        if top["coupon"] == coupon:
            saran = (f"Kupon <b>{escape(core.COUPON_LABELS[coupon])}</b> sudah menjadi pilihan dengan peluang tertinggi "
                     f"untuk pengguna ini.")
        else:
            saran = (f"Kupon <b>{escape(core.COUPON_LABELS[top['coupon']])}</b> berpeluang <b>{core.fmt_pct(top['proba'])}</b> "
                     f"diterima, tertinggi dari lima jenis kupon.")
        ui.html(f"""
        <div class="vch" style="padding:22px 34px;border-radius:22px;background:#DCEEE5;margin-bottom:10px;">
        <div style="font-size:0.82rem;font-weight:700;color:#147E78;margin-bottom:6px;">Saran untuk pengguna ini</div>
        <div style="font-size:0.95rem;line-height:1.5;">{saran}</div></div>
        """)
        st.page_link("views/rekomendasi.py", label="Lihat rekomendasi lengkap", icon=":material/arrow_forward:")

        ringkas = " · ".join([
            core.label("coupon", coupon), core.label("expiration", core.get_input("expiration")),
            core.label("destination", core.get_input("destination")), core.label("passanger", core.get_input("passanger")),
            core.label("time", core.get_input("time")), core.label("weather", core.get_input("weather")),
        ])
        ui.html(f'<div class="cp-card" style="margin-top:14px;padding:18px 22px;font-size:0.82rem;line-height:1.6;color:#4A5A57;">'
                f'<b style="color:#263B39;">Ringkasan input</b><br>{escape(ringkas)}</div>')
