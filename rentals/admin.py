from django.contrib import admin
from .models import Car, Booking, RentalRequest
from django.utils.html import format_html
from django.urls import path
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .models import Office, OfficeRating, PartnerSignup
from .models import CompanyDocument
from .models import Profile


@admin.register(Office)
class OfficeAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'location', 'average_rating', 'is_blocked', 'is_approved')
    list_filter = ('is_blocked', 'is_approved')
    actions = ['approve_selected_offices', 'block_selected_offices']

    @admin.action(description="Approve selected offices")
    def approve_selected_offices(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, "Selected offices have been approved.")

    @admin.action(description="Block selected offices")
    def block_selected_offices(self, request, queryset):
        queryset.update(is_blocked=True)
        self.message_user(request, "Selected offices have been blocked.")


@admin.register(OfficeRating)
class OfficeRatingAdmin(admin.ModelAdmin):
    list_display = ('office', 'user', 'rating', 'comment', 'created_at')
    list_filter = ('rating', 'office')
    search_fields = ('office__name', 'user__username', 'comment')


# ✅ Car and Booking admin
admin.site.register(Car)
admin.site.register(Booking)


@admin.register(RentalRequest)
class RentalRequestAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'car_make', 'car_model', 'year', 'status', 'approve_and_add_button')
    list_filter = ('status', 'submitted_at')
    actions = ['approve_selected_requests']

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('approve/<int:request_id>/', self.admin_site.admin_view(self.process_approval), name='approve_rentalrequest'),
        ]
        return custom_urls + urls

    def approve_and_add_button(self, obj):
        if obj.status == 'pending':
            return format_html(
                '<a class="button" href="{}">Approve & Add Car</a>',
                f'approve/{obj.id}/'
            )
        return "✓ Already Approved"
    approve_and_add_button.short_description = 'Action'

    def process_approval(self, request, request_id):
        rental_request = get_object_or_404(RentalRequest, pk=request_id)

        if rental_request.status == 'approved':
            self.message_user(request, "This request is already approved.", level=messages.WARNING)
            return redirect('..')

        Car.objects.create(
            brand=rental_request.car_make,
            model=rental_request.car_model,
            year=rental_request.year,
            price_per_day=0.00,
            location="Unknown",
            is_available=True
        )

        rental_request.status = 'approved'
        rental_request.save()

        self.message_user(request, f"✅ Car '{rental_request.car_make} {rental_request.car_model}' added and request approved.", level=messages.SUCCESS)
        return redirect('..')


@admin.register(PartnerSignup)
class PartnerSignupAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'full_name', 'business_email', 'business_type', 'mobile_number', 'license', 'submitted_at')
    search_fields = ('company_name', 'business_email')


@admin.register(CompanyDocument)
class CompanyDocumentAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'business_license_link', 'registration_certificate_link', 'uploaded_at')
    search_fields = ('company_name',)

    def business_license_link(self, obj):
        if obj.business_license:
            return format_html('<a href="{}" target="_blank">View License</a>', obj.business_license.url)
        return "No file"
    business_license_link.short_description = "Business License"

    def registration_certificate_link(self, obj):
        if obj.registration_certificate:
            return format_html('<a href="{}" target="_blank">View Certificate</a>', obj.registration_certificate.url)
        return "No file"
    registration_certificate_link.short_description = "Registration Certificate"


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'user_type')
    list_filter = ('user_type',)