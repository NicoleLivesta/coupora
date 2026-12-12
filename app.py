"""Coupora - aplikasi prediksi penerimaan kupon (Final Project Pembelajaran Mesin, Nicole Livesta)."""
import streamlit as st

import core
import ui

st.set_page_config(page_title="Coupora · Prediksi Penerimaan Kupon", page_icon="assets/favicon.png",
                   layout="wide", initial_sidebar_state="expanded")
ui.apply_theme()
core.init_inputs()

PAGES = [
    st.Page("views/beranda.py", title="Beranda", icon=":material/home:", default=True),
    st.Page("views/prediksi.py", title="Prediksi Kupon", icon=":material/schedule:"),
    st.Page("views/rekomendasi.py", title="Rekomendasi Kupon", icon=":material/format_list_numbered:"),
    st.Page("views/evaluasi.py", title="Evaluasi Model", icon=":material/bar_chart:"),
    st.Page("views/tentang_data.py", title="Tentang Data", icon=":material/database:"),
    st.Page("views/profil.py", title="Profil", icon=":material/person:"),
]

# Navigasi bawaan disembunyikan, lalu sidebar disusun sendiri: logo, menu, identitas
current = st.navigation(PAGES, position="hidden")
ui.sidebar_brand()
with st.sidebar:
    for page in PAGES:
        if page.title == current.title:
            ui.nav_active(page.title)
        else:
            st.page_link(page, label=page.title, icon=page.icon)
    st.write("")
ui.sidebar_credit()
current.run()
