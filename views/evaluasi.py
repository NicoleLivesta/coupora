import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import core
import ui

info = core.load_info()
ev = info["evaluation"]
best_name = info["model_name"]
summary = pd.DataFrame(ev["summary"]).set_index("Model")
best = summary.loc[best_name]
base_acc = next(r for r in ev["test_metrics"] if r["Model"].startswith("Majority"))["Accuracy"]
MODEL_COLORS = {"Gradient Boosting": ui.TEAL, "SVM": ui.LAV, "Random Forest": ui.PEACH}
order = summary.sort_values("Test Accuracy", ascending=False).index.tolist()

ui.page_header("Evaluasi Model",
               f"Tiga algoritma diuji pada {ev['test_rows']:,} data uji yang tidak dipakai saat training. ".replace(",", ".")
               + f"{best_name} terpilih sebagai model Coupora.",
               colors=(ui.MINT, ui.CREAM, ui.LAV_LT), blob=ui.LAV)

# ---- metrik model terbaik (voucher)
metrics = [("Accuracy", core.fmt_pct(best["Test Accuracy"], 2), ui.TEAL, "#FFFFFF", "#E8F4F1"),
           ("Precision", core.fmt_num(best["Test Precision"]), ui.SAGE, ui.INK, "#2F4A46"),
           ("Recall", core.fmt_num(best["Test Recall"]), ui.PEACH_LT, ui.INK, "#5A4330"),
           ("F1-score", core.fmt_num(best["Test F1-score"]), ui.LAV_LT, ui.INK, "#3F3770"),
           ("ROC-AUC", core.fmt_num(best["Test ROC-AUC"]), ui.CREAM, ui.INK, ui.MUTED)]
for col, (lbl, val, bg, fg, sub) in zip(st.columns(5), metrics):
    with col:
        border = "border:1px solid #E6DACB;" if bg == ui.CREAM else ""
        ui.html(f'<div class="vch" style="padding:18px 26px;border-radius:20px;background:{bg};color:{fg};{border}margin-bottom:14px;">'
                f'<div style="font-size:0.78rem;color:{sub};">{lbl}</div>'
                f'<div style="font-size:1.75rem;font-weight:800;">{val}</div></div>')

c1, c2 = st.columns(2, gap="medium")
with c1:
    with st.container(border=True, key="card_evaluasi_1"):
        st.markdown("**Perbandingan tiga model**")
        st.caption(f"Accuracy pada data uji · garis putus-putus = tebakan kelas mayoritas ({core.fmt_pct(base_acc, 2)})")
        rev = order[::-1]
        fig = go.Figure(go.Bar(
            x=[summary.loc[m, "Test Accuracy"] * 100 for m in rev], y=rev, orientation="h",
            marker=dict(color=[MODEL_COLORS[m] for m in rev], cornerradius=8),
            text=[core.fmt_pct(summary.loc[m, "Test Accuracy"], 2) for m in rev], textposition="outside",
            hovertemplate="%{y}: %{x:.2f}%<extra></extra>"))
        fig.add_vline(x=base_acc * 100, line_dash="dash", line_color="#B4532A")
        fig.update_xaxes(range=[0, 100], ticksuffix="%")
        st.plotly_chart(ui.style_fig(fig, 230), use_container_width=True, config=ui.PLOTLY_CONFIG)
        table = pd.DataFrame({
            "Model": order,
            "F1-score": [core.fmt_num(summary.loc[m, "Test F1-score"]) for m in order],
            "ROC-AUC": [core.fmt_num(summary.loc[m, "Test ROC-AUC"]) for m in order],
            "CV Accuracy": [core.fmt_num(summary.loc[m, "CV Accuracy"]) for m in order],
            "Parameter terbaik": [summary.loc[m, "Parameter terbaik"] for m in order],
        })
        st.dataframe(table, hide_index=True, use_container_width=True)
        agree = info.get("comparison", {}).get("test_agreement_all_models")
        if agree:
            st.caption(f"Ketiga model memberi prediksi yang sama pada {core.fmt_pct(agree, 2)} data uji. "
                       f"Perbedaan terjadi terutama pada skenario dengan peluang mendekati 50%.")

with c2:
    with st.container(border=True, key="card_evaluasi_2"):
        st.markdown("**Kurva ROC**")
        st.caption("Makin dekat ke pojok kiri atas, makin baik model membedakan kupon diterima dan ditolak.")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(color="#C9BBA7", dash="dash"),
                                 name="Tebakan acak", hoverinfo="skip"))
        for m in order[::-1]:
            roc = ev["roc"][m]
            fig.add_trace(go.Scatter(x=roc["fpr"], y=roc["tpr"], mode="lines",
                                     name=f"{m} · {core.fmt_num(roc['auc'])}",
                                     line=dict(color=MODEL_COLORS[m], width=3.5 if m == best_name else 2.2),
                                     hovertemplate="FPR %{x:.2f}<br>TPR %{y:.2f}<extra>" + m + "</extra>"))
        fig.update_xaxes(title="False Positive Rate", range=[0, 1])
        fig.update_yaxes(title="True Positive Rate", range=[0, 1.02])
        st.plotly_chart(ui.style_fig(fig, 400), use_container_width=True, config=ui.PLOTLY_CONFIG)

c3, c4 = st.columns([1, 1.25], gap="medium")
with c3:
    cm = ev["confusion_matrix"][best_name]
    total = cm["TN"] + cm["FP"] + cm["FN"] + cm["TP"]
    f = lambda v: f"{v:,}".replace(",", ".")
    ui.html(f"""
    <div class="cp-card"><div style="font-weight:700;font-size:1.05rem;">Confusion matrix · {best_name}</div>
    <div style="font-size:0.82rem;color:#5B6B68;margin:4px 0 14px;">Baris = kenyataan, kolom = prediksi model</div>
    <div style="display:grid;grid-template-columns:90px repeat(2,minmax(0,1fr));gap:8px;font-size:0.82rem;">
    <span></span><span style="text-align:center;font-weight:600;color:#5B6B68;">Pred. ditolak</span>
    <span style="text-align:center;font-weight:600;color:#5B6B68;">Pred. diterima</span>
    <span style="align-self:center;font-weight:600;color:#5B6B68;">Ditolak</span>
    <div style="padding:16px 8px;border-radius:16px;background:#B8DCCB;text-align:center;"><div style="font-size:1.6rem;font-weight:800;">{f(cm['TN'])}</div><div>benar ditolak</div></div>
    <div style="padding:16px 8px;border-radius:16px;background:#FBE3C8;text-align:center;"><div style="font-size:1.6rem;font-weight:800;">{f(cm['FP'])}</div><div>false positive</div></div>
    <span style="align-self:center;font-weight:600;color:#5B6B68;">Diterima</span>
    <div style="padding:16px 8px;border-radius:16px;background:#FBE3C8;text-align:center;"><div style="font-size:1.6rem;font-weight:800;">{f(cm['FN'])}</div><div>false negative</div></div>
    <div style="padding:16px 8px;border-radius:16px;background:#147E78;color:#FFFFFF;text-align:center;"><div style="font-size:1.6rem;font-weight:800;">{f(cm['TP'])}</div><div>benar diterima</div></div>
    </div>
    <div style="font-size:0.82rem;color:#5B6B68;margin-top:14px;line-height:1.6;">Benar {f(cm['TN'] + cm['TP'])} dari {f(total)} data uji.
    Kesalahan terbanyak: memprediksi diterima padahal ditolak (false positive).</div></div>
    """)

with c4:
    with st.container(border=True, key="card_evaluasi_3"):
        st.markdown("**Faktor paling berpengaruh**")
        st.caption("Penurunan accuracy saat atribut diacak (permutation importance, poin persentase)")
        imp = pd.DataFrame(ev["feature_importance"]).head(10).iloc[::-1]
        names = [core.ATTR_NAMES.get(a, a) for a in imp["Atribut"]]
        vals = imp["Penurunan accuracy (poin %)"]
        colors = [ui.TEAL if v == vals.max() else "#3E9A8F" if v > 3 else ui.LAV for v in vals]
        fig = go.Figure(go.Bar(x=vals, y=names, orientation="h", marker=dict(color=colors, cornerradius=6),
                               text=[core.fmt_num(v, 2) for v in vals], textposition="outside",
                               hovertemplate="%{y}: %{x:.2f} poin<extra></extra>"))
        fig.update_xaxes(range=[0, vals.max() * 1.18])
        st.plotly_chart(ui.style_fig(fig, 380), use_container_width=True, config=ui.PLOTLY_CONFIG)

# ---- akurasi per jenis kupon (voucher)
st.markdown("**Akurasi per jenis kupon**")
st.caption(f"{best_name} dibandingkan tebakan kelas mayoritas untuk tiap jenis kupon")
per = ev["per_coupon"]
acc_key = next(k for k in per[0] if k.startswith("Accuracy"))
BG = [ui.LAV_LT, ui.MINT, ui.MINT, ui.PEACH_LT, ui.PEACH_LT]
for col, row, bg in zip(st.columns(5), per, BG):
    with col:
        acc_txt = core.fmt_num(row[acc_key], 1) + "%"
        gain_txt = "+" + core.fmt_num(row["Peningkatan vs majority (poin %)"], 1) + " poin"
        ui.html(f'<div class="vch" style="--ny:80px;padding:16px 24px;border-radius:18px;background:{bg};margin-bottom:12px;">'
                f'<div style="font-size:0.82rem;font-weight:700;">{core.COUPON_SHORT[row["Jenis kupon"]]}</div>'
                f'<div style="font-size:1.6rem;font-weight:800;">{acc_txt}</div>'
                f'<div class="tear" style="margin:8px -12px;"></div>'
                f'<div style="font-size:0.75rem;">{gain_txt}</div></div>')

with st.expander("Lihat semua metrik (baseline dan setelah tuning)"):
    tm = pd.DataFrame(ev["test_metrics"]).set_index("Model")
    st.dataframe(tm.style.format("{:.4f}"), use_container_width=True)
    st.caption("Baseline = parameter default. Tuned = hasil GridSearchCV 5-fold pada data latih.")
