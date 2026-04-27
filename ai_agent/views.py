from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from rentals.models import Car
from django.shortcuts import render
import joblib
import numpy as np
from django.http import JsonResponse
import joblib
import pandas as pd
import os
import joblib

def predict_rental_price(request):
    predicted_price = None
    error_message = None

    if request.method == 'POST':
        try:
            make = request.POST.get('make', '').strip()
            model_name = request.POST.get('model_name', '').strip()
            year = int(request.POST.get('year', 0))
            fuel = request.POST.get('fuel', '').strip()
            vehicle_type = request.POST.get('vehicle_type', '').strip()
            engine_hp = float(request.POST.get('engine_hp', 0))
            msrp = float(request.POST.get('msrp', 0))

            # Load dataset to check if car exists
            BASE_DIR = os.path.dirname(os.path.abspath(__file__))
            dataset_path = os.path.join(BASE_DIR, "ml", "rideease_rental_dataset_900.csv")
            df = pd.read_csv(dataset_path)

            # Convert dataset text to lowercase for case-insensitive matching
            df['Make_lower'] = df['Make'].astype(str).str.lower().str.strip()
            df['Model_lower'] = df['Model'].astype(str).str.lower().str.strip()

            # Convert user input to lowercase
            make_lower = make.lower()
            model_lower = model_name.lower()

            # Check if the car exists (case-insensitive)
            if make_lower not in df['Make_lower'].values and model_lower not in df['Model_lower'].values:
                error_message = f"⚠️ Car '{make} {model_name}' not found in database."
            else:
                # Encode text (same logic used during training)
                def encode_text(value):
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

                # Load model and predict
                model_path = os.path.join(BASE_DIR, "ml", "demand_model.pkl")
                model = joblib.load(model_path)
                predicted_price = model.predict(sample)[0]

        except Exception as e:
            error_message = f"⚠️ An error occurred: {str(e)}"

    return render(request, 'ai_agent/predict_price.html', {
        'predicted_price': predicted_price,
        'error_message': error_message
    })


# تحميل النموذج المدرب
demand_model = joblib.load("ai_agent/ml/demand_model.pkl")

def predict_demand_api(request):
    """
    📈 AI Agent: Predict car demand based on price and fuel type.
    """
    try:
        # إدخال افتراضي (يمكنك لاحقًا ربطه بالـ Dashboard)
        price = float(request.GET.get("price", 50000))  # قيمة سعر افتراضية
        fuel_type_index = int(request.GET.get("fuel_type_index", 1))  # Diesel مثلاً

        # التنبؤ بالطلب
        prediction = demand_model.predict([[price, fuel_type_index]])[0]

        # التنبؤ للأشهر القادمة (زيادة بسيطة تدريجية)
        forecast = [round(prediction * (1 + i * 0.05), 2) for i in range(6)]

        return JsonResponse({
            "status": "✅ Prediction successful",
            "input": {"price": price, "fuel_type_index": fuel_type_index},
            "forecast_next_6_months": forecast
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)




# -------------------------------
# 1️⃣ Intelligent Search Agent
# -------------------------------
@csrf_exempt
def intelligent_search(request):
    if request.method == "GET":
        return JsonResponse({"message": "🔍 AI Search Agent is working!"})
    elif request.method == "POST":
        data = json.loads(request.body.decode('utf-8'))
        query = data.get("query", "")
        return JsonResponse({"result": f"Results for: {query}"})
    return JsonResponse({"error": "Invalid method"}, status=405)


# -------------------------------
# 2️⃣ Car Recommendation Agent
# -------------------------------
def recommend_cars(request, car_id):
    try:
        # جلب كل السيارات من قاعدة البيانات
        cars = Car.objects.all().values(
            'id', 'brand', 'model', 'body_type', 'price_per_day',
            'number_of_seats', 'fuel_type', 'transmission_type'
        )
        df = pd.DataFrame(list(cars))

        if df.empty:
            return JsonResponse({"error": "🚫 No cars found in the database"}, status=404)

        # التأكد أن السيارة المطلوبة موجودة
        if car_id not in df['id'].values:
            return JsonResponse({"error": f"Car with id {car_id} not found"}, status=404)

        # تحويل القيم النصية إلى أرقام لتسهيل حساب التشابه
        for col in ['body_type', 'fuel_type', 'transmission_type', 'brand', 'model']:
            df[col + '_code'] = df[col].astype('category').cat.codes

        # اختيار الأعمدة العددية والمشفرة
        features = df[['price_per_day', 'number_of_seats',
                       'body_type_code', 'fuel_type_code',
                       'transmission_type_code', 'brand_code', 'model_code']]

        # حساب مصفوفة التشابه باستخدام cosine similarity
        similarity = cosine_similarity(features)

        # تحديد فهرس السيارة المطلوبة
        idx = df.index[df['id'] == car_id][0]

        # اختيار أعلى 5 سيارات متشابهة
        similar_indices = similarity[idx].argsort()[::-1][1:6]
        recommendations = df.iloc[similar_indices][[
            'id', 'brand', 'model', 'body_type', 'price_per_day'
        ]]

        return JsonResponse({
            "car_id": car_id,
            "recommendations": recommendations.to_dict(orient='records')
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def generate_report(request):
    try:
        cars = Car.objects.all().values(
            'brand', 'model', 'body_type', 'price_per_day', 'number_of_seats'
        )
        df = pd.DataFrame(list(cars))
        avg_price = df['price_per_day'].mean() if not df.empty else 0

        report = {
            "total_cars": len(df),
            "average_price_per_day": round(float(avg_price), 2),
            "body_type_counts": df['body_type'].value_counts().to_dict(),
        }
        return JsonResponse({"status": "✅ Report generated", "report": report})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def analyze_complaint_api(request):
    try:
        if request.method == "POST":
            data = json.loads(request.body.decode("utf-8"))
            complaint = data.get("complaint", "")

            if not complaint:
                return JsonResponse({"error": "❌ Complaint text is missing"}, status=400)

            # تحليل بسيط للمشاعر بناءً على كلمات مفتاحية (بدون نموذج)
            complaint_lower = complaint.lower()
            if any(word in complaint_lower for word in ["bad", "poor", "late", "broken", "expensive", "angry"]):
                sentiment = "Negative 😞"
            elif any(word in complaint_lower for word in ["good", "great", "fast", "amazing", "perfect", "helpful"]):
                sentiment = "Positive 😄"
            else:
                sentiment = "Neutral 😐"

            response = {
                "complaint": complaint,
                "sentiment": sentiment,
                "analysis": "Basic keyword-based sentiment analysis"
            }
            return JsonResponse(response)

        return JsonResponse({"error": "Method not allowed"}, status=405)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)



@csrf_exempt
def predict_demand_api(request):
    """
    🔮 AI Demand Prediction Agent
    يحاول يتنبأ بمدى الطلب المتوقع على السيارات
    بناءً على السعر وعدد المقاعد ونوع الوقود.
    """
    try:
        cars = Car.objects.all().values('id', 'brand', 'price_per_day', 'number_of_seats', 'fuel_type')
        df = pd.DataFrame(list(cars))

        if df.empty:
            return JsonResponse({"error": "🚫 No cars found in the database"}, status=404)

        # ترميز نوع الوقود إلى أرقام
        df['fuel_type_code'] = df['fuel_type'].astype('category').cat.codes

        # نموذج بسيط للتنبؤ بالطلب
        df['predicted_demand_score'] = (
            (1 / (df['price_per_day'] + 1)) * 100 +
            (df['number_of_seats'] * 5) +
            (df['fuel_type_code'] * 2)
        )

        # تصنيف النتائج
        df['predicted_demand_level'] = pd.cut(
            df['predicted_demand_score'],
            bins=[0, 50, 100, 150, 500],
            labels=['Low', 'Medium', 'High', 'Very High']
        )

        results = df[['id', 'brand', 'price_per_day', 'predicted_demand_level']].to_dict(orient='records')

        return JsonResponse({
            "status": "✅ Demand prediction complete",
            "results": results
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
def fraud_check_api(request):
    """
    🚨 Fraud Detection Agent
    يتحقق من الأسعار المشبوهة للسيارات بمقارنة السعر مع المتوسط والانحراف المعياري.
    """
    try:
        cars = Car.objects.all().values('id', 'brand', 'price_per_day', 'is_available', 'year')
        df = pd.DataFrame(list(cars))

        if df.empty:
            return JsonResponse({"error": "🚫 No cars found in the database"}, status=404)

        # 🧠 تحويل السعر إلى float لتفادي أخطاء Decimal
        df['price_per_day'] = df['price_per_day'].astype(float)

        # حساب المتوسط والانحراف المعياري
        avg_price = df['price_per_day'].mean()
        std_price = df['price_per_day'].std()

        # تحديد الأسعار المشبوهة
        df['fraud_flag'] = df['price_per_day'].apply(
            lambda x: '⚠️ Suspicious (Too Low)' if x < avg_price - 2 * std_price else
                      ('⚠️ Suspicious (Too High)' if x > avg_price + 2 * std_price else '✅ Normal')
        )

        results = df[['id', 'brand', 'price_per_day', 'fraud_flag']].to_dict(orient='records')

        return JsonResponse({
            "status": "✅ Fraud analysis complete",
            "average_price": round(float(avg_price), 2),
            "results": results
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)



def dashboard(request):
    return render(request, "ai_agent/dashboard.html")
