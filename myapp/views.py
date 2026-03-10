from django.shortcuts import render,redirect,get_object_or_404
from .models import *
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.hashers import make_password

# Create your views here.

def home(request):
    return render(request, 'index.html')

def login_view(request):
    if request.method == "POST":
        email = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, email=email, password=password)

        if user is not None:

            # 🔴 BLOCKED USERS CANNOT LOGIN
            if user.status == "Blocked":
                messages.error(request, "Your account has been blocked by admin.")
                return redirect('login')

            # 🟡 SERVICE PROVIDER MUST BE APPROVED
            if user.role == "Service Provider" and user.status != "Approved":
                messages.error(request, "Your account is waiting for admin approval.")
                return redirect('login')

            login(request, user)
            return redirect('/')

        else:
            messages.error(request, "Invalid email or password")

    return render(request, 'login.html')


def register_view(request):
    if request.method == "POST":

        fullname = request.POST.get('fullname')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        role = request.POST.get('role')
        service_type = request.POST.get('service_type')

        profile = request.FILES.get('profile')
        document = request.FILES.get('document')

        # Email validation
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect('register')

        # Password validation
        if len(password) < 6:
            messages.error(request, "Password must be at least 6 characters.")
            return redirect('register')

        # Phone validation
        if not phone.isdigit() or len(phone) != 10:
            messages.error(request, "Phone number must be 10 digits.")
            return redirect('register')

        # Service provider validation
        if role == "Service Provider":

            if not service_type:
                messages.error(request, "Please select service type.")
                return redirect('register')

            if not document:
                messages.error(request, "Please upload your document.")
                return redirect('register')

            status = "Pending"

        else:
            status = "Approved"

        user = User.objects.create_user(
            email=email,
            password=password,
            fullname=fullname,
            phone=phone,
            address=address,
            role=role,
            service_type=service_type if role == "Service Provider" else None,
            profile=profile,
            document=document,
            status=status
        )

        messages.success(request, "Registration successful!")
        return redirect('login')

    return render(request, 'register.html')



from django.contrib.auth.decorators import login_required

@login_required
def logout_view(request):
    logout(request)
    return redirect('home')



@login_required
def manage_users(request):
    if request.user.role != "Admin":
        return redirect('home')

    users = User.objects.all()
    return render(request, "admin/manage_users.html", {"users": users})


@login_required
def block_user(request, user_id):
    if request.user.role != "Admin":
        return redirect('home')

    user = get_object_or_404(User, id=user_id)
    user.status = "Blocked"
    user.save()
    ActivityLog.objects.create(
    user=request.user,
    action=f"Blocked user: {user.fullname}"
)
    return redirect('manage_users')


@login_required
def unblock_user(request, user_id):
    if request.user.role != "Admin":
        return redirect('home')

    user = get_object_or_404(User, id=user_id)
    user.status = "Approved"
    user.save()
    return redirect('manage_users')


@login_required
def delete_user(request, user_id):
    if request.user.role != "Admin":
        return redirect('home')

    user = get_object_or_404(User, id=user_id)
    user.delete()
    return redirect('manage_users')


@login_required
def edit_user(request, user_id):
    if request.user.role != "Admin":
        return redirect('home')

    user = get_object_or_404(User, id=user_id)

    if request.method == "POST":
        user.fullname = request.POST.get("fullname")
        user.phone = request.POST.get("phone")
        user.address = request.POST.get("address")
        user.save()
        messages.success(request, "User updated successfully")
        return redirect('manage_users')

    return render(request, "admin/edit_user.html", {"user": user})


@login_required
def manage_providers(request):
    if request.user.role != "Admin":
        return redirect('home')

    providers = User.objects.filter(role="Service Provider")
    return render(request, "admin/manage_providers.html", {"providers": providers})


@login_required
def approve_provider(request, provider_id):
    if request.user.role != "Admin":
        return redirect('home')

    provider = get_object_or_404(User, id=provider_id)
    provider.status = "Approved"
    provider.save()
    ActivityLog.objects.create(
    user=request.user,
    action=f"Approved provider: {provider.fullname}"
)
    messages.success(request, "Provider Approved Successfully")
    return redirect('manage_providers')


@login_required
def block_provider(request, provider_id):
    if request.user.role != "Admin":
        return redirect('home')

    provider = get_object_or_404(User, id=provider_id)
    provider.status = "Blocked"
    provider.save()
    messages.success(request, "Provider Blocked")
    return redirect('manage_providers')


def delete_provider(request, provider_id):
    provider = get_object_or_404(User, id=provider_id, role="Service Provider")

    provider.delete()
    messages.success(request, "Service Provider deleted successfully.")

    return redirect('manage_providers')


def manage_services(request):
    services = Service.objects.all()
    return render(request, 'admin/manage_services.html', {'services': services})


# 🔹 Add Service
def add_service(request):

    categories = Category.objects.all()
    providers = User.objects.filter(role="Service Provider", status="Approved")

    if request.method == "POST":
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        category_id = request.POST.get('category')
        provider_id = request.POST.get('provider')
        image = request.FILES.get('image')

        Service.objects.create(
            name=name,
            description=description,
            price=price,
            category_id=category_id,
            provider_id=provider_id,  # ✅ ADD THIS
            image=image
        )

        return redirect('manage_services')

    return render(request, 'admin/add_service.html', {
        'categories': categories,
        'providers': providers  # ✅ ADD THIS
    })


# 🔹 Edit Service
def edit_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)

    if request.method == "POST":
        service.name = request.POST.get('name')
        service.description = request.POST.get('description')
        service.price = request.POST.get('price')

        if request.FILES.get('image'):
            service.image = request.FILES.get('image')

        service.save()
        messages.success(request, "Service updated successfully.")
        return redirect('manage_services')

    return render(request, 'admin/edit_service.html', {'service': service})


# 🔹 Delete Service
def delete_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    service.delete()
    messages.success(request, "Service deleted successfully.")
    return redirect('manage_services')


# 🔹 User View Services
from django.db.models import Avg

def user_services(request):

    categories = Category.objects.all()
    services = Service.objects.all()

    selected_category = request.GET.get('category')

    if selected_category:
        services = services.filter(category__id=selected_category)

    context = {
        'services': services,
        'categories': categories,
        'selected_category': selected_category
    }

    return render(request, 'services.html', context)

def service_detail(request, service_id):

    service = get_object_or_404(Service, id=service_id)

    reviews = Review.objects.filter(service=service)

    average_rating = reviews.aggregate(Avg('rating'))['rating__avg']

    return render(request, 'service_detail.html', {
        'service': service,
        'reviews': reviews,
        'average_rating': average_rating
    })

@login_required
def add_review(request, service_id):

    service = get_object_or_404(Service, id=service_id)

    # Only allow review if booking completed
    completed_booking = Booking.objects.filter(
        user=request.user,
        service=service,
        status="Completed"
    ).exists()

    if not completed_booking:
        messages.error(request, "You can review only after service completion.")
        return redirect('service_detail', service_id=service.id)

    if request.method == "POST":
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')

        Review.objects.create(
            service=service,
            user=request.user,
            rating=rating,
            comment=comment
        )

        messages.success(request, "Review submitted successfully.")
        return redirect('service_detail', service_id=service.id)




from datetime import date

@login_required
def book_service(request, service_id):

    service = get_object_or_404(Service, id=service_id)

    if request.method == "POST":

        booking_date = request.POST.get('booking_date')
        booking_time = request.POST.get('booking_time')
        address = request.POST.get('address')

        # ✅ Prevent Past Date
        if booking_date < str(date.today()):
            messages.error(request, "You cannot select a past date.")
            return redirect('book_service', service_id=service.id)

        Booking.objects.create(
            user=request.user,
            service=service,
            booking_date=booking_date,
            booking_time=booking_time,
            address=address
        )

        ActivityLog.objects.create(
            user=request.user,
            action=f"Booked service: {service.name}"
        )

        messages.success(request, "Service booked successfully!")
        return redirect('user_bookings')

    return render(request, 'book_service.html', {
        'service': service
    })


# 🔹 USER VIEW OWN BOOKINGS
@login_required
def user_bookings(request):
    bookings = Booking.objects.filter(user=request.user)
    return render(request, 'my_bookings.html', {'bookings': bookings})


# 🔹 ADMIN VIEW ALL BOOKINGS
def manage_bookings(request):
    bookings = Booking.objects.all().order_by('-created_at')
    return render(request, 'admin/manage_bookings.html', {'bookings': bookings})


# 🔹 ADMIN UPDATE BOOKING STATUS
def update_booking_status(request, booking_id, status):
    booking = Booking.objects.get(id=booking_id)
    booking.status = status
    booking.save()
    ActivityLog.objects.create(
    user=request.user,
    action=f"Updated booking {booking.id} to {status}"
)
    messages.success(request, "Booking status updated.")
    return redirect('manage_bookings')


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    if booking.status == "Pending":
        booking.status = "Cancelled"
        booking.save()

        ActivityLog.objects.create(
            user=request.user,
            action=f"Cancelled booking ID {booking.id}"
        )

        messages.success(request, "Booking cancelled successfully.")
    else:
        messages.error(request, "Only pending bookings can be cancelled.")

    return redirect('user_bookings')


from .models import Payment
import uuid


# 🔹 USER MAKE PAYMENT
@login_required
def make_payment(request, booking_id):

    booking = Booking.objects.get(id=booking_id)

    if request.method == "POST":
        payment_method = request.POST.get('payment_method')

        Payment.objects.create(
            booking=booking,
            transaction_id=str(uuid.uuid4())[:8],
            amount=booking.service.price,
            payment_method=payment_method,
            status="Success"
        )
        ActivityLog.objects.create(
    user=request.user,
    action=f"Made payment for booking ID {booking.id}"
)

        messages.success(request, "Payment Successful!")
        return redirect('user_bookings')

    return render(request, 'make_payment.html', {'booking': booking})


# 🔹 USER REQUEST REFUND
@login_required
def request_refund(request, payment_id):
    payment = Payment.objects.get(id=payment_id)
    payment.status = "Refund Requested"
    payment.save()
    messages.success(request, "Refund request submitted.")
    return redirect('user_bookings')


# 🔹 ADMIN MANAGE PAYMENTS
def manage_payments(request):
    payments = Payment.objects.all().order_by('-created_at')
    return render(request, 'admin/manage_payments.html', {'payments': payments})


# 🔹 ADMIN VERIFY PAYMENT
def verify_payment(request, payment_id):
    payment = Payment.objects.get(id=payment_id)
    payment.status = "Success"
    payment.save()
    messages.success(request, "Payment verified.")
    return redirect('manage_payments')


# 🔹 ADMIN APPROVE REFUND
def approve_refund(request, payment_id):
    payment = Payment.objects.get(id=payment_id)
    payment.status = "Refunded"
    payment.save()
    ActivityLog.objects.create(
    user=request.user,
    action=f"Approved refund for payment {payment.transaction_id}"
)
    messages.success(request, "Refund completed.")
    return redirect('manage_payments')


@login_required
def payment_history(request):

    payments = Payment.objects.filter(
        booking__user=request.user
    ).order_by('-id')

    return render(request, 'payment_history.html', {
        'payments': payments
    })


from django.db.models import Sum, Count
from .models import Booking, Payment, ActivityLog


# 🔹 REPORT DASHBOARD
def reports_dashboard(request):

    total_users = User.objects.count()
    total_providers = User.objects.filter(role="Service Provider").count()
    total_bookings = Booking.objects.count()
    total_payments = Payment.objects.filter(status="Success").count()

    total_revenue = Payment.objects.filter(status="Success").aggregate(Sum('amount'))['amount__sum'] or 0

    context = {
        'total_users': total_users,
        'total_providers': total_providers,
        'total_bookings': total_bookings,
        'total_payments': total_payments,
        'total_revenue': total_revenue,
    }

    return render(request, 'admin/reports_dashboard.html', context)


# 🔹 VIEW ACTIVITY LOGS
@login_required
def system_activity(request):

    logs = ActivityLog.objects.all().order_by('-timestamp')

    total_users = User.objects.count()
    total_providers = User.objects.filter(role="Service Provider").count()
    total_bookings = Booking.objects.count()
    total_revenue = Payment.objects.filter(
        status="Success"
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    context = {
        'logs': logs,
        'total_users': total_users,
        'total_providers': total_providers,
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
    }

    return render(request, 'admin/system_activity.html', context)


@login_required
def provider_profile(request):

    if request.user.role != "Service Provider":
        return redirect('home')

    if request.method == "POST":
        request.user.skills = request.POST.get('skills')
        request.user.experience = request.POST.get('experience')
        request.user.availability = request.POST.get('availability')
        request.user.service_charge = request.POST.get('service_charge')
        request.user.save()

        messages.success(request, "Profile Updated Successfully")
        return redirect('provider_profile')

    return render(request, "provider/manage_profile.html")


@login_required
def provider_bookings(request):

    if request.user.role != "Service Provider":
        return redirect('home')

    bookings = Booking.objects.filter(
        service__provider=request.user
    ).order_by('-id')

    # ✅ Earnings calculation (only completed & paid)
    total_earnings = Payment.objects.filter(
        booking__service__provider=request.user,
        status="Success"
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    return render(request, 'provider/provider_bookings.html', {
        'bookings': bookings,
        'total_earnings': total_earnings
    })

@login_required
def accept_booking(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        service__provider=request.user
    )

    booking.status = "Confirmed"
    booking.save()

    messages.success(request, "Booking accepted successfully.")
    return redirect('provider_bookings')


@login_required
def reject_booking(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        service__provider=request.user
    )

    booking.status = "Rejected"
    booking.save()

    messages.error(request, "Booking rejected.")
    return redirect('provider_bookings')


@login_required
def complete_booking(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        service__provider=request.user
    )

    booking.status = "Completed"
    booking.save()

    messages.success(request, "Service Marked as Completed")
    return redirect('provider_bookings')





@login_required
def make_payment(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    # 🚫 Prevent payment if not confirmed
    if booking.status != "Confirmed":
        messages.error(request, "Payment allowed only after provider confirmation.")
        return redirect('user_bookings')

    if request.method == "POST":
        payment_method = request.POST.get('payment_method')

        Payment.objects.create(
            booking=booking,
            transaction_id=str(uuid.uuid4())[:8],
            amount=booking.service.price,
            payment_method=payment_method,
            status="Success"
        )
        booking.status = "Completed"
        booking.save()

        messages.success(request, "Payment Successful!")
        return redirect("payment_history")

    return render(request, 'make_payment.html', {'booking': booking})



@login_required
def profile_view(request):

    if request.method == "POST":

        request.user.fullname = request.POST.get("fullname")
        request.user.phone = request.POST.get("phone")
        request.user.address = request.POST.get("address")

        # ✅ Update Profile Image
        if request.FILES.get("profile"):
            request.user.profile = request.FILES.get("profile")

        # Provider extra fields
        if request.user.role == "Service Provider":
            request.user.skills = request.POST.get("skills")
            request.user.experience = request.POST.get("experience")
            request.user.availability = request.POST.get("availability")
            request.user.service_charge = request.POST.get("service_charge")

        request.user.save()

        messages.success(request, "Profile Updated Successfully")
        return redirect("profile")

    return render(request, "profile.html")

@login_required
def my_earnings(request):

    # Get completed bookings for logged-in provider
    completed_bookings = Booking.objects.filter(
        service__provider=request.user,
        status="Completed"
    )

    # Calculate total earnings
    total_earnings = completed_bookings.aggregate(
        total=Sum("service__price")
    )["total"] or 0

    context = {
        "completed_bookings": completed_bookings,
        "total_earnings": total_earnings
    }

    return render(request, "provider/earnings.html", context)


@login_required
def my_ratings(request):

    # Get all reviews for this provider's services
    reviews = Review.objects.filter(
        service__provider=request.user
    ).select_related("user", "service")

    # Calculate average rating
    average_rating = reviews.aggregate(
        avg=Avg("rating")
    )["avg"]

    total_reviews = reviews.count()

    context = {
        "reviews": reviews,
        "average_rating": average_rating,
        "total_reviews": total_reviews
    }

    return render(request, "provider/ratings.html", context)



