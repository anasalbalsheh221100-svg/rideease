import joblib
import pandas as pd
import os

# === Load the trained model ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(BASE_DIR, "demand_model.pkl")
model = joblib.load(model_path)

# === Get user input ===
print("\n🚗 Enter the car details to predict the daily rental price:\n")

make = input("Car make (e.g., Toyota, Tesla, Hyundai): ")
model_name = input("Car model (e.g., Corolla, Model 3, Ioniq 5): ")
year = int(input("Manufacture year (e.g., 2021): "))
fuel = input("Fuel type (Gasoline / Hybrid / Electric): ")
vehicle_type = input("Vehicle type (Sedan / SUV / Hatchback): ")
engine_hp = float(input("Engine horsepower (e.g., 150): "))
msrp = float(input("Global price (MSRP in USD): "))

# === Encode text features into numeric form ===
def encode_text(value):
    """Simple text encoder (converts string into numeric hash)"""
    return sum(ord(c) for c in value) % 1000

sample = pd.DataFrame([{
    'Make': encode_text(make),
    'Model': encode_text(model_name),
    'Year': year,
    'FuelType': encode_text(fuel),
    'VehicleType': encode_text(vehicle_type),
    'EngineHP': engine_hp,
    'MSRP': msrp
}])

# === Predict rental price ===
predicted_price = model.predict(sample)[0]
print(f"\n💰 Predicted daily rental price: {predicted_price:.2f} JOD")
