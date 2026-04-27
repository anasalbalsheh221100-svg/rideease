from django.urls import path
from . import views

urlpatterns = [
    path('search/', views.intelligent_search, name='ai_search'),
    path('recommend/<int:car_id>/', views.recommend_cars, name='ai_recommend'),
    path('report/', views.generate_report, name='ai_report'),
    path('complaint/analyze/', views.analyze_complaint_api, name='ai_complaint'),
    path('demand/predict/', views.predict_demand_api, name='ai_demand'),
    path('fraud/check/', views.fraud_check_api, name='ai_fraud'),
    path('dashboard/', views.dashboard, name='ai_dashboard'),
    path('demand/predict/', views.predict_demand_api, name='ai_demand'),
    path('predict/', views.predict_rental_price, name='predict_price'),

]
