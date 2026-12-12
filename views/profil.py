import streamlit as st

import core
import ui

info = core.load_info()
best = next(r for r in info["evaluation"]["summary"] if r["Model"] == info["model_name"])
photo = ui.image_b64(core.BASE_DIR / "assets" / "profil_nicole.jpg")

ui.page_header("Profil", "Pengembang, identitas project, dan informasi mata kuliah di balik Coupora.",
               colors=(ui.PEACH_LT, ui.CREAM, ui.MINT), blob=ui.SAGE)

MAIL_ICON = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
             'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3"/>'
             '<path d="M3 7l9 6 9-6"/></svg>')
CODE_ICON = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
             'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 9l-4 3 4 3M16 9l4 3-4 3M14 5l-4 14"/></svg>')
LINK = ("display:inline-flex;align-items:center;gap:8px;padding:8px 14px;margin:0 8px 8px 0;border-radius:999px;"
        "background:#FFFFFF;color:#263B39;font-size:0.82rem;font-weight:600;text-decoration:none;")
PILL = "display:inline-block;padding:9px 15px;margin:0 8px 8px 0;border-radius:14px;background:rgba(255,255,255,.16);font-size:0.88rem;"

ui.html(f"""
<div class="vch" style="position:relative;overflow:hidden;padding:32px 44px;border-radius:28px;margin-bottom:20px;
background:linear-gradient(135deg,#147E78 0%,#2E9A8C 60%,#5FB3A1 100%);color:#FFFFFF;display:flex;flex-wrap:wrap;gap:36px;align-items:center;">
<div class="cp-blob" style="width:260px;height:260px;right:-60px;bottom:-150px;background:#F5B66A;opacity:.55;filter:blur(70px);"></div>
<div class="cp-blob" style="width:200px;height:200px;left:220px;top:-120px;background:#8172D5;opacity:.4;filter:blur(70px);"></div>
<div style="position:relative;flex:none;padding:10px;border-radius:26px;background:#FBF8F2;">
<img src="data:image/jpeg;base64,{photo}" alt="Foto Nicole Livesta"
style="display:block;width:210px;height:210px;object-fit:cover;object-position:50% 30%;border-radius:18px;"></div>
<div style="position:relative;flex:1 1 340px;display:flex;flex-direction:column;gap:10px;">
<span style="align-self:flex-start;padding:6px 14px;border-radius:999px;background:rgba(255,255,255,.18);font-size:0.82rem;font-weight:700;">Pengembang Coupora</span>
<div style="font-size:2.4rem;font-weight:800;letter-spacing:-1px;line-height:1.1;">Nicole Livesta</div>
<div style="font-size:1rem;line-height:1.6;">Mahasiswa Teknik Informatika, Politeknik Caltex Riau. Membangun Coupora sebagai
final project mata kuliah Pembelajaran Mesin, dari persiapan data hingga deployment aplikasi.</div>
<div><span style="{PILL}"><b>NIM</b> 2455301148</span><span style="{PILL}"><b>Kelas</b> 3 TID</span>
<span style="{PILL}"><b>Prodi</b> Teknik Informatika</span></div>
<div><a href="mailto:nicole24ti@mahasiswa.pcr.ac.id" style="{LINK}">{MAIL_ICON}nicole24ti@mahasiswa.pcr.ac.id</a>
<a href="https://github.com/NicoleLivesta" target="_blank" style="{LINK}">{CODE_ICON}github.com/NicoleLivesta</a></div>
</div></div>
""")

left, right = st.columns([3, 2], gap="medium")
with left:
    rows = [
        ("Judul", "Perbandingan Algoritma Random Forest, Gradient Boosting, dan Support Vector Machine untuk Prediksi "
                  "Penerimaan Kupon Berdasarkan Karakteristik Pengguna dan Kondisi Perjalanan"),
        ("Dataset", "In-Vehicle Coupon Recommendation, UCI Machine Learning Repository (12.684 baris, 26 kolom)"),
        ("Jenis masalah", "Klasifikasi biner (kupon diterima / ditolak)"),
        ("Algoritma", "Random Forest, Gradient Boosting, SVM"),
        ("Model terpilih", f"{info['model_name']} · akurasi {core.fmt_pct(best['Test Accuracy'], 2)} · "
                           f"ROC-AUC {core.fmt_num(best['Test ROC-AUC'])}"),
        ("Teknologi", "Python, pandas, scikit-learn, Google Colab, Streamlit"),
    ]
    body = "".join(f'<div style="display:grid;grid-template-columns:140px minmax(0,1fr);gap:12px;padding:11px 0;'
                   f'border-top:1px solid #E6DACB;font-size:0.9rem;line-height:1.5;"><span style="color:#5B6B68;font-weight:600;">'
                   f'{k}</span><span>{v}</span></div>' for k, v in rows)
    ui.html(f'<div class="cp-card"><div style="font-size:1.2rem;font-weight:700;margin-bottom:12px;">Identitas project</div>{body}</div>')

with right:
    items = [("Dosen Pengampu", "Assad Hidayat, S.Kom., M.Kom."), ("AIL / PLP", "Rezky Kurniawan, S.Tr.Kom."),
             ("Tahun Ajaran", "2026/2027"), ("Institusi", "Politeknik Caltex Riau")]
    body = "".join(f'<div style="margin-bottom:10px;"><div style="font-size:0.75rem;font-weight:700;color:#5A4330;">{k}</div>'
                   f'<div style="font-size:0.95rem;font-weight:600;">{v}</div></div>' for k, v in items)
    ui.html(f"""
    <div class="vch" style="--ny:99px;padding:26px 34px;border-radius:24px;background:#FBE3C8;margin-bottom:18px;">
    <div style="font-size:0.75rem;font-weight:800;letter-spacing:1px;color:#9A4A22;">MATA KULIAH</div>
    <div style="font-size:1.5rem;font-weight:800;letter-spacing:-0.5px;margin-top:6px;">Pembelajaran Mesin</div>
    <div class="tear" style="margin:14px -14px;"></div>{body}</div>
    """)

st.markdown("**Perjalanan project**")
steps = [("PROGRESS I", "Data Preparation", "Eksplorasi, cleaning, feature engineering, dan pipeline preprocessing",
          ui.MINT, ui.TEAL, "#2F4A46"),
         ("PROGRESS II", "Modelling & Evaluation", "Training, tuning, dan evaluasi tiga algoritma", ui.LAV_LT, "#5446A8", "#3F3770"),
         ("FINAL PROJECT", "Deployment", "Model terbaik disajikan sebagai aplikasi web Coupora", ui.PEACH_LT, "#9A4A22", "#5A4330")]
for col, (tag, title, desc, bg, fg, sub) in zip(st.columns(3), steps):
    with col:
        ui.html(f'<div class="vch" style="padding:20px 30px;border-radius:20px;background:{bg};margin-bottom:12px;">'
                f'<div style="font-size:0.75rem;font-weight:800;color:{fg};">{tag}</div>'
                f'<div style="font-size:1.05rem;font-weight:700;margin:4px 0;">{title.replace("&", "&amp;")}</div>'
                f'<div style="font-size:0.82rem;color:{sub};line-height:1.5;">{desc}</div></div>')
