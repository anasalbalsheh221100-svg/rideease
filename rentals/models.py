from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.models import User


# ✅ 1. نوع المستخدم
class Profile(models.Model):
    USER_TYPES = (
        ('customer', 'Customer'),
        ('owner', 'Office Owner'),
        ('admin', 'Admin'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    user_type = models.CharField(max_length=10, choices=USER_TYPES, default='customer')

    def __str__(self):
        return f"{self.user.username} - {self.user_type}"


# ✅ 2. مكتب التأجير
class Office(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=255)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='offices')
    rating = models.FloatField(default=0.0)
    is_blocked = models.BooleanField(default=False)  # ⬅️ تمت إضافته هنا
    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    def average_rating(self):
        ratings = self.ratings.all()
        if ratings.exists():
            return round(sum(r.rating for r in ratings) / ratings.count(), 2)
        return 0



# ✅ 3. السيارة مرتبطة بمكتب وتأخذ كل خصائص الفلترة
class Car(models.Model):
    daily_rate = models.DecimalField(max_digits=8, decimal_places=2, default=30.00)
    image = models.ImageField(upload_to='car_images/', null=True, blank=True)
    office = models.ForeignKey(
        Office,
        on_delete=models.CASCADE,
        related_name='cars',
        null=False,
        blank=False
    )
    brand = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.IntegerField()
    price_per_day = models.DecimalField(max_digits=7, decimal_places=2)
    location = models.CharField(max_length=200)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # ✅ الحقول الإضافية للفلاتر
    fuel_type = models.CharField(max_length=50, choices=[
        ('Petrol', 'Petrol'),
        ('Diesel', 'Diesel'),
        ('Electric', 'Electric'),
        ('Hybrid', 'Hybrid'),
    ], default='Petrol')

    transmission_type = models.CharField(max_length=50, choices=[
        ('Automatic', 'Automatic'),
        ('Manual', 'Manual'),
    ], default='Automatic')

    number_of_seats = models.PositiveIntegerField(default=4)
    engine_size = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    battery_range = models.PositiveIntegerField(null=True, blank=True)
    color = models.CharField(max_length=50, default='White')
    body_type = models.CharField(max_length=50, choices=[
        ('Sedan', 'Sedan'),
        ('SUV', 'SUV'),
        ('Hatchback', 'Hatchback'),
        ('Truck', 'Truck'),
        ('Van', 'Van'),
        ('Convertible', 'Convertible'),
    ], default='Sedan')
    shipping_available = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.brand} {self.model} ({self.year})"


# ✅ 4. حجز سيارة



class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    customer_name = models.CharField(max_length=100)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=15)
    start_date = models.DateField()
    end_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=10,
        choices=[('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')],
        default='pending'
    )

    def __str__(self):
        return f"Booking for {self.car} by {self.customer_name}"


# ✅ 5. طلب من صاحب مكتب لإضافة سيارة
class RentalRequest(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    car_make = models.CharField(max_length=100)
    car_model = models.CharField(max_length=100)
    year = models.PositiveIntegerField()
    license_plate = models.CharField(max_length=20)
    agreed_to_terms = models.BooleanField(default=False)

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} - {self.car_make} {self.car_model}"


class OfficeRating(models.Model):
    office = models.ForeignKey(Office, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField()  # 1 إلى 5
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.office.name} - {self.rating}"
class PartnerSignup(models.Model):
    is_approved = models.BooleanField(default=False)  # ✅ حقل الموافقة
    company_name = models.CharField(max_length=100)
    full_name = models.CharField(max_length=100)  # NEW: combine first + last name as in the form
    business_type = models.CharField(
        max_length=20,
        choices=[
            ('owner', 'Owner'),
            ('partner', 'Partner'),
            ('corporate', 'Corporate')
        ]
    )
    business_email = models.EmailField()
    mobile_number = models.CharField(max_length=20)
    license = models.CharField(
        max_length=10,
        choices=[('yes', 'Yes'), ('no', 'No')]
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.company_name} ({self.business_email})"


    def __str__(self):
        return f"{self.company_name} ({self.business_email})"
class CompanyDocument(models.Model):
    company_name = models.CharField(max_length=100)
    business_license = models.FileField(upload_to='company_documents/business_license/')
    registration_certificate = models.FileField(upload_to='company_documents/registration_certificate/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Documents for {self.company_name}"
