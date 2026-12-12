"""Logika inti Coupora: memuat model, label Bahasa Indonesia, form input, dan prediksi."""
import json
import os
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

import coupon_features  # wajib di-import sebelum model dimuat (dipakai FunctionTransformer di dalam pipeline)

BASE_DIR = Path(__file__).resolve().parent
# Folder model dan file info bisa diganti lewat environment variable (dipakai saat pengujian)
MODEL_DIR = Path(os.environ.get("COUPORA_MODEL_DIR", BASE_DIR))
MODEL_PATH = MODEL_DIR / "coupon_model.joblib"
INFO_PATH = Path(os.environ.get("COUPORA_INFO", BASE_DIR / "model_info.json"))


# --------------------------------------------------------------------------- model
@st.cache_resource(show_spinner="Memuat model...")
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_info():
    with open(INFO_PATH, encoding="utf-8") as f:
        return json.load(f)


def has_comparison():
    """True jika model_info.json memuat daftar model pembanding (Random Forest dan SVM)."""
    files = load_info().get("comparison", {}).get("files", {})
    return len(files) > 1 and all((MODEL_DIR / f).exists() for f in files.values())


@st.cache_resource(show_spinner="Memuat model pembanding...")
def load_compare_models():
    """Ketiga model: model utama memakai objek yang sama dengan load_model()."""
    info = load_info()
    models = {}
    for name, fname in info["comparison"]["files"].items():
        models[name] = load_model() if name == info["model_name"] else joblib.load(MODEL_DIR / fname)
    return models


def compare_predictions(df):
    """Peluang diterima dari ketiga model untuk satu baris input. Model utama di urutan pertama."""
    info = load_info()
    order = [r["Model"] for r in sorted(info["evaluation"]["summary"], key=lambda r: -r["Test Accuracy"])]
    models = load_compare_models()
    order = [info["model_name"]] + [m for m in order if m != info["model_name"] and m in models]
    return [(name, float(models[name].predict_proba(df)[0, 1])) for name in order]


# --------------------------------------------------------------------------- label
COUPON_LABELS = {
    "Bar": "Bar",
    "Coffee House": "Kedai Kopi",
    "Carry out & Take away": "Bawa Pulang (Take Away)",
    "Restaurant(<20)": "Restoran Hemat (< $20)",
    "Restaurant(20-50)": "Restoran Menengah ($20–50)",
}
COUPON_SHORT = {
    "Bar": "Bar", "Coffee House": "Kedai Kopi", "Carry out & Take away": "Take Away",
    "Restaurant(<20)": "Restoran Hemat", "Restaurant(20-50)": "Restoran Menengah",
}
COUPON_ORDER = ["Coffee House", "Carry out & Take away", "Restaurant(<20)", "Restaurant(20-50)", "Bar"]
HABIT_OF_COUPON = coupon_features.COUPON_TO_HABIT
HABIT_PLACE = {
    "Bar": "pergi ke bar", "CoffeeHouse": "pergi ke kedai kopi", "CarryAway": "membeli makanan take away",
    "RestaurantLessThan20": "makan di restoran hemat", "Restaurant20To50": "makan di restoran menengah",
}
HABIT_VALUE_LABELS = {
    "never": "Tidak pernah", "less1": "Kurang dari 1 kali", "1~3": "1–3 kali",
    "4~8": "4–8 kali", "gt8": "Lebih dari 8 kali",
}

LABELS = {
    "coupon": COUPON_LABELS,
    "expiration": {"2h": "2 jam", "1d": "1 hari"},
    "destination": {"Home": "Pulang ke rumah", "Work": "Berangkat kerja", "No Urgent Place": "Tanpa tujuan mendesak"},
    "passanger": {"Alone": "Sendiri", "Friend(s)": "Bersama teman", "Kid(s)": "Bersama anak", "Partner": "Bersama pasangan"},
    "time": {"7AM": "07.00", "10AM": "10.00", "2PM": "14.00", "6PM": "18.00", "10PM": "22.00"},
    "weather": {"Sunny": "Cerah", "Rainy": "Hujan", "Snowy": "Bersalju"},
    "temperature": {30: "Dingin (30°F ≈ -1°C)", 55: "Sejuk (55°F ≈ 13°C)", 80: "Hangat (80°F ≈ 27°C)"},
    "gender": {"Female": "Perempuan", "Male": "Laki-laki"},
    "age": {"below21": "Di bawah 21 tahun", "21": "21–25 tahun", "26": "26–30 tahun", "31": "31–35 tahun",
            "36": "36–40 tahun", "41": "41–45 tahun", "46": "46–49 tahun", "50plus": "50 tahun ke atas"},
    "maritalStatus": {"Single": "Lajang", "Married partner": "Menikah", "Unmarried partner": "Tinggal bersama pasangan",
                      "Divorced": "Cerai", "Widowed": "Janda/Duda"},
    "has_children": {0: "Tidak", 1: "Ya"},
    "education": {"Some High School": "SMA (tidak tamat)", "High School Graduate": "Lulus SMA",
                  "Some college - no degree": "Kuliah (belum lulus)", "Associates degree": "Diploma (D3)",
                  "Bachelors degree": "Sarjana (S1)", "Graduate degree (Masters or Doctorate)": "Pascasarjana (S2/S3)"},
    "occupation": {
        "Architecture & Engineering": "Arsitektur & Teknik",
        "Arts Design Entertainment Sports & Media": "Seni, Desain, Hiburan, Olahraga & Media",
        "Building & Grounds Cleaning & Maintenance": "Kebersihan & Perawatan Gedung",
        "Business & Financial": "Bisnis & Keuangan",
        "Community & Social Services": "Layanan Sosial & Kemasyarakatan",
        "Computer & Mathematical": "Komputer & Matematika",
        "Construction & Extraction": "Konstruksi & Pertambangan",
        "Education&Training&Library": "Pendidikan, Pelatihan & Perpustakaan",
        "Farming Fishing & Forestry": "Pertanian, Perikanan & Kehutanan",
        "Food Preparation & Serving Related": "Penyiapan & Penyajian Makanan",
        "Healthcare Practitioners & Technical": "Tenaga Kesehatan Profesional",
        "Healthcare Support": "Penunjang Kesehatan",
        "Installation Maintenance & Repair": "Instalasi, Pemeliharaan & Perbaikan",
        "Legal": "Hukum",
        "Life Physical Social Science": "Ilmu Hayati, Fisika & Sosial",
        "Management": "Manajemen",
        "Office & Administrative Support": "Administrasi Perkantoran",
        "Personal Care & Service": "Perawatan & Layanan Pribadi",
        "Production Occupations": "Produksi",
        "Protective Service": "Keamanan & Perlindungan",
        "Retired": "Pensiunan",
        "Sales & Related": "Penjualan",
        "Student": "Pelajar/Mahasiswa",
        "Transportation & Material Moving": "Transportasi & Pengangkutan Barang",
        "Unemployed": "Tidak bekerja",
    },
    "income": {
        "Less than $12500": "Kurang dari $12.500", "$12500 - $24999": "$12.500 – $24.999",
        "$25000 - $37499": "$25.000 – $37.499", "$37500 - $49999": "$37.500 – $49.999",
        "$50000 - $62499": "$50.000 – $62.499", "$62500 - $74999": "$62.500 – $74.999",
        "$75000 - $87499": "$75.000 – $87.499", "$87500 - $99999": "$87.500 – $99.999",
        "$100000 or More": "$100.000 atau lebih",
    },
    **{h: HABIT_VALUE_LABELS for h in HABIT_PLACE},
}

# Dua atribut gabungan: jarak dan arah lokasi kupon
DISTANCE_OPTIONS = {"lt15": "Kurang dari 15 menit", "15to25": "15–25 menit", "ge25": "25 menit atau lebih"}
DISTANCE_TO_RAW = {"lt15": (0, 0), "15to25": (1, 0), "ge25": (1, 1)}
DIRECTION_OPTIONS = {"same": "Searah", "opp": "Berlawanan arah"}
DIRECTION_TO_RAW = {"same": (1, 0), "opp": (0, 1)}

FIELD_TITLES = {
    "coupon": "Jenis kupon", "expiration": "Masa berlaku", "destination": "Tujuan perjalanan",
    "passanger": "Penumpang", "time": "Waktu", "weather": "Cuaca", "temperature": "Suhu",
    "Bar": "Ke bar", "CoffeeHouse": "Ke kedai kopi", "CarryAway": "Beli makanan take away",
    "RestaurantLessThan20": "Ke restoran hemat (< \\$20)", "Restaurant20To50": "Ke restoran menengah (\\$20–50)",
    "gender": "Jenis kelamin", "age": "Usia", "maritalStatus": "Status pernikahan", "has_children": "Punya anak",
    "education": "Pendidikan", "occupation": "Pekerjaan", "income": "Pendapatan per tahun",
    "distance": "Jarak ke lokasi kupon", "direction": "Arah lokasi kupon",
}
# Nama atribut untuk grafik feature importance
ATTR_NAMES = {
    "coupon": "Jenis kupon", "CoffeeHouse": "Kebiasaan ke kedai kopi", "Bar": "Kebiasaan ke bar",
    "expiration": "Masa berlaku", "occupation": "Pekerjaan", "destination": "Tujuan perjalanan",
    "education": "Pendidikan", "income": "Pendapatan", "maritalStatus": "Status pernikahan",
    "Restaurant20To50": "Kebiasaan ke restoran menengah", "RestaurantLessThan20": "Kebiasaan ke restoran hemat",
    "time": "Waktu", "age": "Usia", "direction_same": "Arah searah", "has_children": "Punya anak",
    "passanger": "Penumpang", "gender": "Jenis kelamin", "weather": "Cuaca", "temperature": "Suhu",
    "direction_opp": "Arah berlawanan", "CarryAway": "Kebiasaan take away",
    "toCoupon_GEQ15min": "Jarak ≥ 15 menit", "toCoupon_GEQ25min": "Jarak ≥ 25 menit",
}

TRIP_FIELDS = ["destination", "passanger", "time", "weather"]
HABIT_FIELDS = list(HABIT_PLACE)
ADVANCED_FIELDS = ["gender", "age", "maritalStatus", "has_children", "education", "occupation", "income", "temperature"]
COMBINED_FIELDS = ["distance", "direction"]


def label(field, raw):
    return LABELS.get(field, {}).get(raw, str(raw))


# --------------------------------------------------------------------------- state input
def _options(field):
    info = load_info()
    if field == "distance":
        return list(DISTANCE_OPTIONS)
    if field == "direction":
        return list(DIRECTION_OPTIONS)
    if field == "coupon":
        return COUPON_ORDER
    return info["features"][field]["options"]


def _format(field):
    if field == "distance":
        return lambda v: DISTANCE_OPTIONS[v]
    if field == "direction":
        return lambda v: DIRECTION_OPTIONS[v]
    return lambda v: label(field, v)


def init_inputs():
    """Nilai awal: modus setiap atribut (dari model_info.json). Disimpan sekali per sesi."""
    if st.session_state.get("_inputs_ready"):
        return
    feats = load_info()["features"]
    for field, meta in feats.items():
        if field.startswith(("toCoupon", "direction")):
            continue
        st.session_state.setdefault(f"inp_{field}", meta["default"])
    d15, d25 = feats["toCoupon_GEQ15min"]["default"], feats["toCoupon_GEQ25min"]["default"]
    st.session_state.setdefault("inp_distance", next(k for k, v in DISTANCE_TO_RAW.items() if v == (d15, d25)))
    st.session_state.setdefault("inp_direction", "same" if feats["direction_same"]["default"] == 1 else "opp")
    st.session_state["_inputs_ready"] = True


def get_input(field):
    return st.session_state[f"inp_{field}"]


def input_widget(field, page):
    """Selectbox yang nilainya tersimpan bersama di session_state (dipakai di beberapa halaman)."""
    opts = _options(field)
    current = get_input(field)
    value = st.selectbox(FIELD_TITLES[field], opts, index=opts.index(current),
                         format_func=_format(field), key=f"w_{page}_{field}")
    return value


def render_input_form(page, include_coupon=True):
    """Form input bersama. Mengembalikan dict {field: nilai} dari widget (belum disimpan)."""
    values = {}

    def grid(fields):
        cols = st.columns(2)
        for i, f in enumerate(fields):
            with cols[i % 2]:
                values[f] = input_widget(f, page)

    if include_coupon:
        section_title("Kupon", "#E97942")
        grid(["coupon", "expiration"])
    section_title("Perjalanan", "#147E78")
    grid(TRIP_FIELDS)
    section_title("Kebiasaan per bulan", "#8172D5")
    grid(HABIT_FIELDS)
    with st.expander("Pengaturan lanjutan · profil, suhu, jarak, dan arah (sudah terisi nilai yang paling umum)"):
        grid(ADVANCED_FIELDS + COMBINED_FIELDS)
    return values


def save_inputs(values):
    for f, v in values.items():
        st.session_state[f"inp_{f}"] = v


def section_title(text, color):
    st.markdown(
        f'<div class="cp-sec"><span style="background:{color}"></span>{text}</div>',
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------- prediksi
def build_row(overrides=None):
    """Susun satu baris data mentah (23 atribut) dari input yang tersimpan."""
    info = load_info()
    row = {}
    for field in info["feature_order"]:
        if field.startswith(("toCoupon", "direction")):
            continue
        row[field] = get_input(field)
    row["toCoupon_GEQ15min"], row["toCoupon_GEQ25min"] = DISTANCE_TO_RAW[get_input("distance")]
    row["direction_same"], row["direction_opp"] = DIRECTION_TO_RAW[get_input("direction")]
    if overrides:
        row.update(overrides)
    return pd.DataFrame([row])[info["feature_order"]]


def predict_proba(df):
    return load_model().predict_proba(df)[:, 1]


def rank_coupons(expiration=None):
    """Peluang diterima untuk kelima jenis kupon, dengan input lain yang sama."""
    overrides = {"expiration": expiration} if expiration else {}
    base = build_row(overrides)
    batch = pd.concat([base.assign(coupon=c) for c in COUPON_ORDER], ignore_index=True)
    probs = predict_proba(batch)
    out = pd.DataFrame({"coupon": COUPON_ORDER, "proba": probs})
    return out.sort_values("proba", ascending=False).reset_index(drop=True)


def fmt_pct(x, digits=1):
    return f"{x * 100:.{digits}f}".replace(".", ",") + "%"


def fmt_num(x, digits=3):
    return f"{x:.{digits}f}".replace(".", ",")
