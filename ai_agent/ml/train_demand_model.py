import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
import joblib
import os
import numpy as np

# 🧭 المسار إلى ملف البيانات
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
data_path = os.path.join(BASE_DIR, "rideease_rental_dataset_900.csv")
model_path = os.path.join(BASE_DIR, "demand_model.pkl")

# 📊 قراءة البيانات
data = pd.read_csv(data_path)

# 🔤 ترميز الأعمدة النصية
le = LabelEncoder()
for col in ['Make', 'Model', 'FuelType', 'VehicleType']:
    data[col] = le.fit_transform(data[col])

# ✂️ فصل الخصائص عن الهدف
X = data[['Make', 'Model', 'Year', 'FuelType', 'VehicleType', 'EngineHP', 'MSRP']]
y = data['rental_price']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 🧠 تدريب النموذج (Random Forest يعطي دقة أفضل بكثير)
model = RandomForestRegressor(n_estimators=150, random_state=42)
model.fit(X_train, y_train)

# 📈 تقييم الأداء
y_pred = model.predict(X_test)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
print(f"✅ Model trained successfully! RMSE = {rmse:.2f} JOD")

# 💾 حفظ النموذج
joblib.dump(model, model_path)
print(f"📦 Model saved at: {model_path}")
