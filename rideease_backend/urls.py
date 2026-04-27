from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from rentals import views
from rentals.views import (
    car_detail, book_car, booking_list, delete_booking,
    edit_booking, rental_request_view, terms_view
)
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # ------------------ لوحة التحكم ------------------
    path('admin/', admin.site.urls),

    # ------------------ الصفحة الرئيسية ------------------
    path('', views.office_list, name='office_list'),

    # ------------------ السيارات والحجوزات ------------------
    path('car/<int:car_id>/', car_detail, name='car_detail'),
    path('car/<int:car_id>/book/', book_car, name='book_car'),
    path('bookings/', booking_list, name='booking_list'),
    path('bookings/delete/<int:booking_id>/', delete_booking, name='delete_booking'),
    path('bookings/edit/<int:booking_id>/', edit_booking, name='edit_booking'),
    path('bookings/history/', views.booking_history_view, name='booking_history'),

    # ------------------ تسجيل الدخول / الخروج / التسجيل ------------------
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register_view, name='register'),

    # ------------------ مالكي المكاتب ------------------
    path('owner/dashboard/', views.owner_dashboard, name='owner_dashboard'),
    path('owner/add-car/', views.add_car, name='add_car'),
    path('owner/edit-car/<int:car_id>/', views.edit_car, name='edit_car'),
    path('owner/delete-car/<int:car_id>/', views.delete_car, name='delete_car'),

    # ------------------ تقييم المكاتب ------------------
    path('office/<int:office_id>/rate/', views.rate_office, name='rate_office'),
    path('office/<int:office_id>/rate/ajax/', views.ajax_rate_office, name='ajax_rate_office'),
    path('prototype/', views.prototype_view, name='prototype'),

    # ------------------ عرض المكاتب والسيارات ------------------
    path('offices/', views.office_list, name='office_list'),
    path('offices/<int:office_id>/', views.office_cars, name='office_cars'),
    path('cars/', views.car_list, name='car_list'),

    # ------------------ الموافقة على الحجوزات ------------------
    path('booking/<int:booking_id>/approve/', views.approve_booking, name='approve_booking'),
    path('booking/<int:booking_id>/reject/', views.reject_booking, name='reject_booking'),

    # ------------------ الطلبات والشروط ------------------
    path('partner-signup/', views.partner_signup_view, name='partner_signup'),
    path('company-documents/', views.company_documents_view, name='company_documents_page'),
    path('submission-success/', views.partner_thank_you_view, name='partner_thank_you'),
    path('rental-request/', rental_request_view, name='rental_request'),
    path('terms/', terms_view, name='terms'),

    # ------------------ استرجاع كلمة المرور ------------------
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='rentals/password_reset.html'
    ), name='password_reset'),

    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='rentals/password_reset_done.html'
    ), name='password_reset_done'),

    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='rentals/password_reset_confirm.html'
    ), name='password_reset_confirm'),

    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='rentals/password_reset_complete.html'
    ), name='password_reset_complete'),

    # ------------------ 🤖 روابط الذكاء الاصطناعي ------------------
    path('ai/', include('ai_agent.urls')),



    path('ai/', include('ai_agent.urls')),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
