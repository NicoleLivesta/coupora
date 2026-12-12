"""Feature engineering untuk model prediksi penerimaan kupon (dipakai notebook dan aplikasi Streamlit)."""
import numpy as np
import pandas as pd

HABIT_ORDER = ["never", "less1", "1~3", "4~8", "gt8"]
COUPON_TO_HABIT = {"Bar": "Bar", "Coffee House": "CoffeeHouse", "Carry out & Take away": "CarryAway",
                   "Restaurant(<20)": "RestaurantLessThan20", "Restaurant(20-50)": "Restaurant20To50"}
HABIT_LEVEL = {v: i for i, v in enumerate(HABIT_ORDER)}


def add_coupon_habit_level(X):
    """Tambahkan fitur coupon_habit_level: frekuensi kunjungan pengguna ke jenis tempat yang sama dengan kupon."""
    X = X.copy()
    level = pd.Series(np.nan, index=X.index, dtype="float64")
    for coupon_type, habit_col in COUPON_TO_HABIT.items():
        m = X["coupon"] == coupon_type
        level[m] = X.loc[m, habit_col].map(HABIT_LEVEL).astype(float)
    X["coupon_habit_level"] = level
    return X
