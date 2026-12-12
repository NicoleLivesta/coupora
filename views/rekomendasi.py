from html import escape

import streamlit as st

import core
import ui

info = core.load_info()
threshold = info["threshold"]
rates = info["data_overview"]["accept_rate_by_coupon"]

ui.page_header("Rekomendasi Kupon",
               "Untuk pengguna dan perjalanan yang sama, Coupora memprediksi kelima jenis kupon lalu "
               "mengurutkannya dari yang paling mungkin diterima.",
               colors=(ui.LAV_LT, ui.CREAM, ui.MINT), blob=ui.SAGE)

# ---- ringkasan input + masa berlaku
chips = [core.label(f, core.get_input(f)) for f in core.TRIP_FIELDS]
chips += [core.label("gender", core.get_input("gender")) + ", " + core.label("age", core.get_input("age"))]
chips += [f"{core.FIELD_TITLES[h].replace(chr(92), '')}: {core.label(h, core.get_input(h)).lower()}"
          for h in ("Bar", "CoffeeHouse")]
left, right = st.columns([3, 1.2], gap="large")
with left:
    ui.html('<div style="font-size:0.82rem;font-weight:700;color:#5B6B68;margin-bottom:8px;">'
            'Profil &amp; perjalanan (terbawa dari halaman Prediksi)</div>'
            + "".join(f'<span class="chip">{escape(c)}</span>' for c in chips))
with right:
    exp = st.segmented_control("Masa berlaku kupon", options=["2h", "1d"],
                               format_func=lambda v: core.label("expiration", v),
                               default=core.get_input("expiration"), key="rek_expiration")
    exp = exp or core.get_input("expiration")

# Streamlit tidak mengizinkan expander di dalam expander (form sudah memuat expander "Pengaturan lanjutan"),
# jadi form dibuka-tutup dengan toggle.
if st.session_state.pop("rek_close_form", False):
    st.session_state["rek_show_form"] = False  # tutup form setelah diperbarui (diatur sebelum toggle dibuat)
if st.toggle("Ubah profil, perjalanan, dan kebiasaan", key="rek_show_form"):
    with st.form("form_rekomendasi", border=False):
        values = core.render_input_form("rek", include_coupon=False)
        if st.form_submit_button("Perbarui Rekomendasi", use_container_width=True):
            core.save_inputs(values)
            st.session_state["rek_close_form"] = True
            st.rerun()

st.write("")
ranking = core.rank_coupons(expiration=exp)
n_yes = int((ranking["proba"] >= threshold).sum())

COLORS = {"Carry out & Take away": ui.TEAL, "Restaurant(<20)": "#3E9A8F", "Coffee House": ui.PEACH,
          "Restaurant(20-50)": ui.TERRA, "Bar": ui.LAV}
STUB = {0: (ui.MINT, ui.TEAL), 1: (ui.PEACH_LT, "#9A4A22"), 2: (ui.LAV_LT, "#5446A8")}

main, side = st.columns([3, 2], gap="large")
with main:
    cards = []
    for i, row in ranking.iterrows():
        c, p = row["coupon"], float(row["proba"])
        name = escape(core.COUPON_LABELS[c])
        ok = p >= threshold
        status = "Diterima" if ok else "Ditolak"
        if i == 0:
            cards.append(f"""
            <div class="tix" style="--nx:101px;position:relative;overflow:hidden;padding:24px 26px;border-radius:24px;margin-bottom:14px;
            background:linear-gradient(130deg,#147E78 0%,#2E9A8C 100%);color:#FFFFFF;display:flex;gap:20px;align-items:center;">
            <div class="cp-blob" style="width:180px;height:180px;right:-50px;bottom:-90px;background:#F5B66A;opacity:.55;filter:blur(50px);"></div>
            <span style="position:relative;flex:none;width:54px;height:54px;border-radius:16px;background:rgba(255,255,255,.18);
            display:flex;align-items:center;justify-content:center;font-size:1.5rem;font-weight:800;">1</span>
            <span class="perf" style="position:relative;margin:-24px 0;border-left-color:rgba(255,255,255,.45);"></span>
            <div style="position:relative;flex:1;display:flex;flex-direction:column;gap:8px;">
            <span style="font-size:0.75rem;font-weight:700;letter-spacing:.5px;">REKOMENDASI UTAMA</span>
            <span style="font-size:1.35rem;font-weight:800;">{name}</span>
            <div style="height:10px;border-radius:99px;background:rgba(255,255,255,.25);">
            <div style="width:{p * 100:.1f}%;height:10px;border-radius:99px;background:#F5B66A;"></div></div></div>
            <div style="position:relative;text-align:right;"><div style="font-size:2.1rem;font-weight:800;">{core.fmt_pct(p)}</div>
            <div style="font-size:0.8rem;">{status}</div></div></div>""")
        else:
            bg, fg = STUB[0] if ok else STUB[1] if i < 4 else STUB[2]
            stat_color = ui.TEAL if ok else "#B4532A"
            cards.append(f"""
            <div class="tix" style="padding:20px 24px;border-radius:20px;margin-bottom:12px;background:#FBF8F2;border:1px solid #E6DACB;
            display:flex;gap:18px;align-items:center;">
            <span style="flex:none;width:44px;height:44px;border-radius:14px;background:{bg};color:{fg};display:flex;
            align-items:center;justify-content:center;font-weight:800;font-size:1.1rem;">{i + 1}</span>
            <span class="perf"></span>
            <div style="flex:1;display:flex;flex-direction:column;gap:8px;"><span style="font-size:1.05rem;font-weight:700;">{name}</span>
            <div class="bar-track" style="height:10px;"><div class="bar-fill" style="height:10px;width:{p * 100:.1f}%;background:{COLORS[c]};"></div></div></div>
            <div style="text-align:right;"><div style="font-size:1.5rem;font-weight:800;">{core.fmt_pct(p)}</div>
            <div style="font-size:0.75rem;font-weight:700;color:{stat_color};">{status}</div></div></div>""")
    ui.html("".join(cards))

with side:
    low = ranking.iloc[-1]
    low_c = low["coupon"]
    habit = core.HABIT_OF_COUPON[low_c]
    habit_val = core.get_input(habit)
    if habit_val in ("never", "less1"):
        freq = ("tidak pernah " + core.HABIT_PLACE[habit] if habit_val == "never"
                else core.HABIT_PLACE[habit] + " kurang dari 1 kali per bulan")
        why = (f"Pengguna ini {freq}. Kebiasaan pada tempat yang sama dengan kupon adalah salah satu "
               f"faktor terkuat dalam model.")
    else:
        why = (f"Tingkat penerimaan kupon {core.COUPON_SHORT[low_c]} di data survei memang termasuk rendah "
               f"({core.fmt_pct(rates[low_c])}), dan kondisi perjalanan ini tidak cukup mengangkat peluangnya.")
    ui.html(f"""
    <div class="cp-card" style="background:#FBE3C8;border:none;">
    <div style="font-size:0.82rem;font-weight:700;color:#9A4A22;margin-bottom:8px;">Mengapa {escape(core.COUPON_SHORT[low_c])} paling rendah?</div>
    <div style="font-size:0.9rem;line-height:1.6;">{escape(why)}</div></div>
    <div class="cp-card"><div style="font-size:0.82rem;font-weight:700;color:#5B6B68;margin-bottom:12px;">Ringkasan</div>
    <div style="display:flex;gap:12px;">
    <div class="vch" style="flex:1;padding:14px 24px;border-radius:16px;background:#DCEEE5;">
    <div style="font-size:1.6rem;font-weight:800;color:#147E78;">{n_yes}</div>
    <div style="font-size:0.75rem;color:#2F4A46;">kupon diprediksi diterima</div></div>
    <div class="vch" style="flex:1;padding:14px 24px;border-radius:16px;background:#FBE3C8;">
    <div style="font-size:1.6rem;font-weight:800;color:#9A4A22;">{5 - n_yes}</div>
    <div style="font-size:0.75rem;color:#5A4330;">kupon diprediksi ditolak</div></div></div>
    <div style="font-size:0.82rem;line-height:1.6;color:#4A5A57;margin-top:12px;">Ambang keputusan 50%.
    Ganti masa berlaku untuk melihat perubahan urutan.</div></div>
    """)