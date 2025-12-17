import random
from datetime import date, timedelta, datetime

from django.shortcuts import render, redirect, HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

from .models import Category, Food, Cart, Order, OrderItem, Feedback

def register(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            return render(request, 'authentication/register.html', {
                'error': 'Username already exists'
            })

        User.objects.create_user(username=username, password=password)
        return redirect('login')

    return render(request, 'authentication/register.html')

def foods_list(request):
    foods = Food.objects.all()
    return render(request, 'user/food_list.html', {'foods': foods})

def order_success(request):
    return render(request, 'user/order_success.html')

def user_login(request):
    if request.method == "POST":
        user = authenticate(
            username=request.POST.get('username'),
            password=request.POST.get('password')
        )
        if user:
            login(request, user)
            return redirect('home')

        return render(request, 'authentication/login.html', {
            'error': 'Invalid credentials'
        })

    return render(request, 'authentication/login.html')

def user_logout(request):
    logout(request)
    return redirect('login')

def _current_time_slot():
    hour = datetime.now().hour
    if 6 <= hour < 10:
        return 'Breakfast'
    elif 11 <= hour < 16:
        return 'Lunch'
    elif 19 <= hour < 21:
        return 'Dinner'
    else:
        return 'not avalaible'


@login_required
def home(request):
    slot = _current_time_slot()
    current_time = datetime.now().strftime('%H:%M')
    foods = Food.objects.filter(is_available_today=True, time_slot=slot)
    categories = Category.objects.all()

    return render(request, 'user/home.html', {
        'foods': foods,
        'categories': categories,
        'auto_time': slot,
        'current_time': current_time
    })

@login_required
def yesterday_menu(request):
    foods = Food.objects.filter(is_available_yesterday=True)

    return render(request, 'user/home.html', {
        'foods': foods,
        'yesterday': True
    })

@login_required
@login_required
def category_food(request, id):
    foods = Food.objects.filter(category_id=id)
    categories = Category.objects.all()
    return render(request, 'user/home.html', {'foods': foods, 'categories': categories})

@login_required
def add_to_cart(request, id):
    food = Food.objects.get(id=id)
    cart_item, created = Cart.objects.get_or_create(user=request.user, food_item=food)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('cart')

@login_required
def cart(request):
    items = Cart.objects.filter(user=request.user)
    total = sum(item.food_item.price * item.quantity for item in items)

    return render(request, 'user/cart.html', {
        'items': items,
        'total': total
    })

@login_required
def remove_cart(request, id):
    Cart.objects.get(id=id).delete()
    return redirect('cart')

@login_required
def feedback(request):
    if request.method == "POST":
        food = None
        food_id = request.POST.get('food_id')
        if food_id:
            food = Food.objects.get(id=food_id)
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '')
        image = request.FILES.get('image')

        fb = Feedback.objects.create(user=request.user, food_item=food, rating=rating, comment=comment, image=image)

        # Send notification email to site admin (console backend in DEBUG)
        try:
            from django.core.mail import EmailMessage
            subject = f"New Feedback from {request.user.username}"
            body_lines = [
                f"User: {request.user.username}",
                f"Email: {request.user.email}",
                f"Rating: {rating}",
                f"Food: {food.name if food else 'N/A'}",
                "",
                "Comment:",
                comment,
                "",
                f"Submitted at: {fb.created_at.strftime('%d-%m-%Y %H:%M:%S')}",
            ]
            email = EmailMessage(subject, '\n'.join(body_lines), settings.DEFAULT_FROM_EMAIL, [settings.EMAIL_HOST_USER or settings.DEFAULT_FROM_EMAIL])
            if image:
                # Attach uploaded image
                image.open()
                email.attach(image.name, image.read(), image.content_type)
            email.send(fail_silently=True)
        except Exception:
            pass

        return redirect('home')

    foods = Food.objects.all()
    return render(request, 'user/feedback.html', {'foods': foods})

@login_required
def admin_orders(request):
    if not request.user.is_staff:
        return redirect('home')

    orders = Order.objects.all().order_by('-id')
    return render(request, 'admin_panel/orders.html', {
        'orders': orders
    })

@login_required
def mark_delivered(request, id):
    if not request.user.is_staff:
        return redirect('home')

    order = Order.objects.get(id=id)
    order.status = "Delivered"
    order.save()

    return redirect('admin_orders')

@login_required
def admin_dashboard(request):
    orders_count = Order.objects.count()
    revenue = sum(o.total_bill for o in Order.objects.all())
    return render(request,'admin_panel/dashboard.html',
                  {'orders': orders_count,'revenue':revenue})

@login_required
def upload_menu(request):
    if not request.user.is_staff:
        return redirect('home')

    if request.method == "POST":
        Food.objects.create(
            name=request.POST.get('name', ''),
            price=request.POST.get('price', 0),
            category_id=request.POST.get('category'),
            image=request.FILES.get('image'),
            time_slot=request.POST.get('time_slot', 'Lunch'),
            description=request.POST.get('description', ''),
            is_available_today=True
        )
        return redirect('admin_orders')

    categories = Category.objects.all()
    return render(request, 'admin_panel/menu_upload.html', {
        'categories': categories
    })

def send_bill_email(user, order):
    subject = "🧾 Smart Canteen - Order Confirmation"

    message = f"""
Hello {user.username},

Your food order has been confirmed successfully.

🪙 Token Number : {order.order_token}
💰 Total Amount : ₹{order.total_bill}
📦 Order Status : {order.status}

Please collect your food when your token is called.

Thank you for choosing Smart Canteen 🍽️
"""

    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [user.email],
        fail_silently=False
    )

@login_required
def place_order(request):
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        return redirect('home')

    total = sum(item.food_item.price * item.quantity for item in cart_items)

    order = Order.objects.create(
        user=request.user,
        total_bill=total
    )

    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            food_item=item.food_item,
            quantity=item.quantity,
            price_at_order=item.food_item.price
        )

    send_bill_email(request.user, order)

    cart_items.delete()

    return render(request, 'user/order_success.html', {
        'order': order,
        'order_items': order.items.all()
    })

def pdf_bill(request, order_id):
    order = Order.objects.get(id=order_id)

    # Allow access if user is owner or staff, or if a valid token is provided
    token = request.GET.get('token')
    if not (request.user.is_authenticated and (request.user == order.user or request.user.is_staff)):
        if not token or token != order.order_token:
            # redirect to login with next param
            from django.contrib.auth.views import redirect_to_login
            return redirect_to_login(request.path)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename=bill.pdf'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    p.setFont("Helvetica-Bold", 18)
    p.drawCentredString(width / 2, height - 50, "SMART CANTEEN BILL")

    p.setFont("Helvetica", 12)
    p.drawString(50, height - 100, f"Customer: {order.user.username}")
    p.drawString(50, height - 130, f"Order Token: {order.order_token}")
    p.drawString(50, height - 160, f"Total Amount: ₹{order.total_bill}")
    p.drawString(50, height - 190, f"Status: {order.status}")
    p.drawString(50, height - 220, f"Date: {order.order_date.strftime('%d-%m-%Y')}")

    p.line(50, height - 240, width - 50, height - 240)

    p.drawString(50, height - 270, "Thank you for ordering from Smart Canteen!")

    p.showPage()
    p.save()

    return response

@login_required
def auto_menu(request):
    slot = _current_time_slot()
    foods = Food.objects.filter(is_available_today=True, time_slot=slot)

    return render(
        request,
        'user/home.html',
        {
            'foods': foods,
            'auto_time': slot
        }
    )