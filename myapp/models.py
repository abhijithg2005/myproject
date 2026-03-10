from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):

    ROLE_CHOICES = (
        ('User', 'User'),
        ('Service Provider', 'Service Provider'),
        ('Admin','Admin')
    )

    SERVICE_CHOICES = (
        ('Electrician', 'Electrician'),
        ('Plumber', 'Plumber'),
        ('Nurse', 'Nurse'),
        ('Cleaner', 'Cleaner'),
        ('Technician', 'Technician'),
    )

    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    fullname = models.CharField(max_length=100, null=True, blank=True)
    address = models.TextField()
    profile = models.ImageField(upload_to="profile/")
    document = models.FileField(upload_to="documents/", null=True, blank=True)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES)
    service_type = models.CharField(max_length=50, choices=SERVICE_CHOICES, null=True, blank=True)
    status = models.CharField(max_length=20, default="Approved")
    skills = models.TextField(null=True, blank=True)
    experience = models.IntegerField(null=True, blank=True)
    availability = models.CharField(max_length=100, null=True, blank=True)
    service_charge = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    username = None

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'user'

    def __str__(self):
        return self.fullname or self.email or "User"

class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name
    

class Service(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to="services/", null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    provider = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'Service Provider'},
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name
    

class Review(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField()
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.fullname} - {self.service.name}"


class Booking(models.Model):

    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)

    booking_date = models.DateField()
    booking_time = models.TimeField()  # ✅ ADD THIS

    address = models.TextField()

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.fullname} - {self.service.name}"


class Payment(models.Model):

    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Success', 'Success'),
        ('Failed', 'Failed'),
        ('Refund Requested', 'Refund Requested'),
        ('Refunded', 'Refunded'),
    )

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    transaction_id = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=50)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.transaction_id



from django.utils import timezone
class ActivityLog(models.Model):

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255)
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user} - {self.action}"


# models.py

class Provider(models.Model):
    fullname = models.CharField(max_length=100)
    email = models.EmailField()
    skills = models.TextField(blank=True, null=True)
    experience = models.IntegerField(blank=True, null=True)
    availability = models.CharField(max_length=100, blank=True, null=True)
    service_charge = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return self.fullname

