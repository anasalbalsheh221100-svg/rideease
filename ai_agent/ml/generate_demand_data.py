import pandas as pd
import numpy as np
import os

# تحديد مكان حفظ الملف
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "car_demand.csv")

# توليد بيانات عشوائية لتدريب النموذج
np.random.seed(42)
brands = ["Toyota", "Hyundai", "Tesla", "BMW", "Kia"]
fuel_types = ["Petrol", "Diesel", "Electric", "Hybrid"]

rows = []
for brand in brands:
    for i in range(24):  # بيانات لـ 24 شهر (سنتين)
        month = i + 1
        price = np.random.randint(20, 100) * 1000
        fuel_type = np.random.choice(fuel_types)
        fuel_idx = fuel_types.index(fuel_type)
        demand = max(5, 200 - price/1000 + np.random.randint(-10, 10))
        rows.append([month, brand, price, fuel_idx, demand])

df = pd.DataFrame(rows, columns=["month", "brand", "price", "fuel_type_index", "demand"])
df.to_csv(csv_path, index=False)

print(f"✅ Dataset created at: {csv_path}")
