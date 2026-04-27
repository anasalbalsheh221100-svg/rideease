import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.http import HttpResponseForbidden

from .models import Car, Booking, Profile, Office, OfficeRating
from .forms import BookingForm, RentalRequestForm, CustomUserCreationForm, CarForm, OfficeRatingForm
from .filters import CarFilter
from django.http import JsonResponse

from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt  # Temporary for testing
from datetime import date
from .forms import PartnerSignupForm
from .models import PartnerSignup
from .models import CompanyDocument
from django.contrib.auth import authenticate  # تأكد إنها مستوردة
from .forms import EmailAuthenticationForm  # استدعاء الفورم الجديد
from django.contrib.auth.models import User
from django.shortcuts import render
import joblib
import numpy as np
from django.http import JsonResponse

# تحميل النموذج عند بدء السيرفر
demand_model = joblib.load("ai_agent/ml/demand_model.pkl")

def predict_demand_api(request):
    """
    توقع الطلب على السيارات القادمة.
    """
    try:
        sample_input = np.array([[50_000, 2]])  # مثال (السعر، نوع الوقود)
        prediction = demand_model.predict(sample_input)[0]

        forecast = [round(prediction * (1 + i * 0.05), 2) for i in range(6)]
        return JsonResponse({"predictions": forecast})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)




def home(request):
    return render(request, 'home.html')




def login_view(request):
    if request.method == 'POST':
        form = EmailAuthenticationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            try:
                user_obj = User.objects.get(email=email)
                user = authenticate(username=user_obj.username, password=password)
                if user is not None:
                    login(request, user)
                    messages.success(request, "Logged in successfully!")
                    return redirect('owner_dashboard' if user.profile.user_type == 'owner' else 'office_list')
                else:
                    messages.error(request, "Invalid email or password.")
            except User.DoesNotExist:
                messages.error(request, "No user found with this email.")
    else:
        form = EmailAuthenticationForm()

    return render(request, 'rentals/login.html', {'form': form})

@login_required
def booking_history_view(request):
    bookings = Booking.objects.filter(user=request.user)
    for booking in bookings:
        delta = (booking.end_date - booking.start_date).days + 1
        booking.days = delta
        booking.cost = booking.car.daily_rate * delta if booking.car.daily_rate else 0
    return render(request, 'rentals/booking_history.html', {'bookings': bookings})


@require_POST
@login_required
def ajax_rate_office(request, office_id):
    if request.user.profile.user_type == 'owner':
        return JsonResponse({'error': 'Office owners cannot rate offices.'}, status=403)

    office = get_object_or_404(Office, id=office_id)

    form = OfficeRatingForm(request.POST)

    if form.is_valid():
        rating = form.save(commit=False)
        rating.office = office
        rating.user = request.user
        rating.save()
        return JsonResponse({'message': 'Rating submitted successfully'})

    # ✅ اطبع الأخطاء في التيرمنال لتحديد السبب
    print("❌ FORM ERRORS:", form.errors)  # أو استخدم logging لو حبيت

    return JsonResponse({'errors': form.errors}, status=400)


def prototype_view(request):
    return render(request, 'rentals/prototype.html')

@login_required
def admin_ratings_view(request):
    if not request.user.profile.user_type == 'admin':
        return HttpResponseForbidden()
    ratings = OfficeRating.objects.all().order_by('-created_at')
    return render(request, 'rentals/admin_ratings.html', {'ratings': ratings})


@login_required
def rate_office(request, office_id):
    if request.user.profile.user_type == 'owner':
        return HttpResponseForbidden("Office owners cannot rate offices.")

    office = get_object_or_404(Office, id=office_id)

    if request.method == 'POST':
        form = OfficeRatingForm(request.POST)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.office = office
            rating.user = request.user
            rating.save()
            messages.success(request, 'Rating submitted successfully.')
            return redirect('office_cars', office_id=office.id)
    else:
        form = OfficeRatingForm()

    return render(request, 'rentals/rate_office.html', {'form': form, 'office': office})


@login_required
def approve_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, car__office__owner=request.user)
    booking.status = 'approved'
    booking.save()
    booking.car.is_available = False
    booking.car.save()
    messages.success(request, "Booking approved. Car is now unavailable.")
    return redirect('owner_dashboard')

@login_required
def reject_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, car__office__owner=request.user)
    booking.status = 'rejected'
    booking.save()
    messages.info(request, "Booking rejected.")
    return redirect('owner_dashboard')

def office_list(request):
    offices = Office.objects.filter(is_blocked=False, is_approved=True)  # ✅ عرض المكاتب المعتمدة فقط
    return render(request, 'rentals/office_list.html', {'offices': offices})
@login_required
def office_cars(request, office_id):
    office = get_object_or_404(Office, id=office_id)
    cars = Car.objects.filter(office=office, is_available=True)
    car_filter = CarFilter(request.GET, queryset=cars)
    return render(request, 'rentals/car_list.html', {
        'office': office,
        'filter': car_filter,
        'cars': car_filter.qs
    })

@login_required
def add_car(request):
    profile = request.user.profile
    office = request.user.offices.first()
    if profile.user_type != 'owner':
        messages.error(request, "Only office owners can add cars.")
        return redirect('office_list')

    if not office or not office.is_approved:
        messages.error(request, "Your office must be approved by the admin before adding cars.")
        return redirect('owner_dashboard')

    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES)
        if form.is_valid():
            car = form.save(commit=False)
            car.owner = request.user
            car.office = office
            car.save()
            messages.success(request, 'Car added successfully!')
            return redirect('owner_dashboard')
    else:
        form = CarForm()
    return render(request, 'rentals/add_car.html', {'form': form})
@login_required
def edit_car(request, car_id):
    car = get_object_or_404(Car, id=car_id, office__owner=request.user)
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES, instance=car)
        if form.is_valid():
            form.save()
            messages.success(request, 'Car updated successfully!')
            return redirect('owner_dashboard')
    else:
        form = CarForm(instance=car)
    return render(request, 'rentals/edit_car.html', {'form': form, 'car': car})

@login_required
def delete_car(request, car_id):
    car = get_object_or_404(Car, id=car_id, office__owner=request.user)
    car.delete()
    messages.success(request, "Car deleted successfully.")
    return redirect('owner_dashboard')

@login_required
def owner_dashboard(request):
    try:
        profile = Profile.objects.get(user=request.user)
        if profile.user_type != 'owner':
            return HttpResponseForbidden("You are not authorized to access this page.")
    except Profile.DoesNotExist:
        return HttpResponseForbidden("Profile not found.")
    cars = Car.objects.filter(office__owner=request.user)
    return render(request, 'rentals/owner_dashboard.html', {'cars': cars})

def car_list(request):
    cars = Car.objects.filter(is_available=True, office__is_approved=True, office__is_blocked=False)
    return render(request, 'rentals/car_list.html', {'cars': cars})

@login_required
def car_detail(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    return render(request, 'rentals/car_detail.html', {'car': car})


@login_required
def book_car(request, car_id):
    if request.user.profile.user_type == 'owner':
        messages.error(request, "Office owners are not allowed to book cars.")
        return redirect('office_list')

    car = get_object_or_404(Car, id=car_id)

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if 'preview' in request.POST and form.is_valid():
            start_date = form.cleaned_data['start_date']
            end_date = form.cleaned_data['end_date']
            num_days = (end_date - start_date).days + 1
            daily_rate = car.price_per_day or 0
            total_cost = num_days * daily_rate

            return render(request, 'rentals/booking_form.html', {
                'form': form,
                'car': car,
                'preview': True,
                'num_days': num_days,
                'daily_rate': daily_rate,
                'total_cost': total_cost
            })

        elif 'confirm' in request.POST and form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.car = car
            booking.save()
            messages.success(request, 'Car booked successfully!')
            return redirect('booking_list')

    else:
        form = BookingForm()

    return render(request, 'rentals/booking_form.html', {'form': form, 'car': car})

@login_required
def booking_list(request):
    try:
        profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        messages.error(request, "Your profile is missing. Contact support.")
        return redirect('office_list')

    if profile.user_type == 'owner':
        cars = Car.objects.filter(office__owner=request.user)
        bookings = Booking.objects.filter(car__in=cars)
    else:
        bookings = Booking.objects.filter(user=request.user)

    return render(request, 'rentals/booking_list.html', {'bookings': bookings})

@login_required
def delete_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    booking.delete()
    messages.success(request, "Booking deleted successfully.")
    return redirect('booking_list')

@login_required
def edit_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if request.method == 'POST':
        form = BookingForm(request.POST, instance=booking)
        if form.is_valid():
            form.save()
            messages.success(request, "Booking updated successfully.")
            return redirect('booking_list')
    else:
        form = BookingForm(instance=booking)
    return render(request, 'rentals/edit_booking.html', {'form': form, 'booking': booking})

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)

            # استخراج الحقول
            first_name = form.cleaned_data.get('first_name')
            last_name = form.cleaned_data.get('last_name')
            email = form.cleaned_data.get('email')

            # توليد username من الاسم الأول والأخير
            username = f"{first_name.lower()}_{last_name.lower()}"

            # تعيين القيم
            user.username = username
            user.first_name = first_name
            user.last_name = last_name
            user.email = email
            user.save()

            # إنشاء الملف الشخصي
            user_type = form.cleaned_data.get('user_type')
            Profile.objects.create(user=user, user_type=user_type)

            # إذا كان مالك مكتب، أنشئ المكتب
            if user_type == 'owner':
                office_name = form.cleaned_data.get('office_name')
                office_location = form.cleaned_data.get('office_location')
                Office.objects.create(name=office_name, location=office_location, owner=user)

            # تسجيل الدخول تلقائيًا
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('office_list')

    else:
        form = CustomUserCreationForm()
    return render(request, 'rentals/register.html', {'form': form})


def rental_request_view(request):
    if request.method == 'POST':
        form = RentalRequestForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your request has been submitted successfully!")
            return redirect('rental_request')
    else:
        form = RentalRequestForm()
    return render(request, 'rentals/rental_request.html', {'form': form})

def terms_view(request):
    return render(request, 'rentals/terms.html')

def partner_signup_view(request):
    if request.method == 'POST':
        form = PartnerSignupForm(request.POST)
        if form.is_valid():
            PartnerSignup.objects.create(**form.cleaned_data)
            messages.success(request, "Thank you for your submission!")
            return render(request, 'rentals/company_documents_page.html') # redirect to homepage
    else:
        form = PartnerSignupForm()
    return render(request, 'rentals/partner_signup.html', {'form': form})
@login_required
def company_documents_view(request):
    if request.method == 'POST':
        # later: handle saving uploaded documents here
        messages.success(request, "Documents uploaded successfully!")
        return redirect('partner_thank_you')  # or Step 3 if you have one
    return render(request, 'rentals/company_documents_page.html')
@login_required
def partner_thank_you_view(request):
    return render(request, 'rentals/submission_success.html')
@login_required
def company_documents_view(request):
    if request.method == 'POST':
        company_name = request.POST.get('company_name')
        business_license = request.FILES.get('business_license')
        registration_certificate = request.FILES.get('registration_certificate')

        if business_license and registration_certificate:
            CompanyDocument.objects.create(
                company_name=company_name,
                business_license=business_license,
                registration_certificate=registration_certificate
            )
            messages.success(request, "Documents uploaded successfully!")
        else:
            messages.warning(request, "Please upload both required documents.")

        return redirect('partner_thank_you')  # or the success page you want

    return render(request, 'rentals/company_documents_page.html')



from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Count
from datetime import date, timedelta
import io
import json

# Try imports; if models missing, endpoints still respond with error message
try:
    from rentals.models import Car, Booking
except Exception:
    Car = None
    Booking = None

# --------- 1) Intelligent Search Bot ---------
@require_http_methods(["GET"])
def intelligent_search(request):
    """
    Simple semantic-ish search over cars using query params:
    - q / query: free text (matches brand/model/location)
    - max_price: float
    - fuel: string (if Car has 'fuel_type')
    """
    if Car is None:
        return JsonResponse({"error": "Car model not found"}, status=500)
    q = request.GET.get("q") or request.GET.get("query") or ""
    qs = Car.objects.all()
    if q:
        qs = qs.filter(location__icontains=q) | qs.filter(brand__icontains=q) | qs.filter(model__icontains=q)
    max_price = request.GET.get("max_price")
    if max_price:
        try:
            qs = qs.filter(price_per_day__lte=float(max_price))
        except ValueError:
            pass
    fuel = request.GET.get("fuel")
    if fuel and hasattr(Car, "fuel_type"):
        qs = qs.filter(fuel_type__icontains=fuel)
    data = [{
        "id": c.id,
        "brand": c.brand,
        "model": c.model,
        "year": c.year,
        "price_per_day": float(c.price_per_day),
        "location": c.location,
    } for c in qs[:20]]
    return JsonResponse({"count": len(data), "results": data})

# --------- 2) Car Recommendation Agent ---------
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd

@require_http_methods(["GET"])
def recommend_cars(request, car_id: int):
    """
    Recommend top-5 similar cars using simple content-based features.
    """
    if Car is None:
        return JsonResponse({"error": "Car model not found"}, status=500)
    cars = list(Car.objects.all().values("id", "brand", "model", "price_per_day", "year"))
    if not cars:
        return JsonResponse([], safe=False)
    df = pd.DataFrame(cars)
    df["brand_enc"] = df["brand"].astype("category").cat.codes
    df["model_enc"] = df["model"].astype("category").cat.codes
    df["price"] = pd.to_numeric(df["price_per_day"], errors="coerce").fillna(df["price_per_day"].median())
    feats = df[["brand_enc", "model_enc", "price", "year"]].fillna(0)
    try:
        target_idx = df.index[df["id"] == car_id][0]
    except IndexError:
        return JsonResponse({"error": "car_id not found"}, status=404)
    sims = cosine_similarity(feats, feats.iloc[[target_idx]]).ravel()
    df["score"] = sims
    recs = df[df["id"] != car_id].sort_values("score", ascending=False).head(5)
    target = df.loc[df["id"] == car_id, ["id", "brand", "model"]].to_dict(orient="records")[0]
    return JsonResponse({
        "target": target,
        "recommendations": recs[["id", "brand", "model", "price_per_day", "year", "score"]].to_dict(orient="records")
    })

# --------- 3) Complaint Prioritization (sentiment baseline) ---------
try:
    from transformers import pipeline
    _sentiment = pipeline("sentiment-analysis")
except Exception:
    _sentiment = None

@require_http_methods(["POST"])
def analyze_complaint_api(request):
    payload = json.loads(request.body.decode("utf-8") or "{}")
    text = payload.get("text", "").strip()
    if not text:
        return JsonResponse({"error": "Missing 'text'"}, status=400)
    if _sentiment is None:
        return JsonResponse({"label": "NEUTRAL", "score": 0.0, "note": "Transformers pipeline unavailable in this environment"})
    result = _sentiment(text)[0]
    return JsonResponse(result)

# --------- 4) Predictive Demand (very simple baseline) ---------
@require_http_methods(["GET"])
def predict_demand_api(request):
    if Booking is None:
        return JsonResponse({"error": "Booking model not found"}, status=500)
    city = request.GET.get("city", "").strip()
    days = int(request.GET.get("days", 30))
    since = date.today() - timedelta(days=days)
    qs = Booking.objects.filter(created_at__gte=since)
    if city and hasattr(Booking, "car"):
        qs = qs.filter(car__location__icontains=city)
    # Aggregate per day
    daily = (qs
             .extra(select={"day": "date(created_at)"})
             .values("day")
             .annotate(cnt=Count("id"))
             .order_by("day"))
    series = [d["cnt"] for d in daily]
    forecast = sum(series[-7:]) / max(len(series[-7:]), 1) if series else 0
    return JsonResponse({"city": city, "window_days": days, "forecast_avg_next_week": forecast, "history": list(daily)})

# --------- 5) Auto Report (PDF minimal) ---------
from reportlab.pdfgen import canvas

@require_http_methods(["GET"])
def generate_report(request):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    c.setTitle("RideEase Weekly Report")
    c.drawString(80, 800, "RideEase — Weekly Report")
    c.drawString(80, 780, "(Demo) Add charts and KPIs here.")
    c.showPage()
    c.save()
    buffer.seek(0)
    resp = HttpResponse(buffer.read(), content_type='application/pdf')
    resp['Content-Disposition'] = 'attachment; filename="rideease_weekly_report.pdf"'
    return resp

# --------- 6) Fraud Check (heuristic stub) ---------
@require_http_methods(["POST"])
def fraud_check_api(request):
    payload = json.loads(request.body.decode("utf-8") or "{}")
    score = 0.0
    if payload.get("same_card_multi_accounts"):
        score += 0.6
    if payload.get("ip_country_mismatch"):
        score += 0.3
    if payload.get("unusual_booking_hours"):
        score += 0.2
    return JsonResponse({"fraud_score": min(score, 1.0)})

