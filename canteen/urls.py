from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('', views.user_login, name='login'),
    path('login/', views.user_login, name='login_page'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),

    # User
    path('foods/', views.foods_list, name='foods'),
    path('home/', views.home, name='home'),
    path('auto-menu/', views.auto_menu, name='auto_menu'),
    path('yesterday/', views.yesterday_menu, name='yesterday'),
    path('category/<int:id>/', views.category_food, name='category_food'),
    path('add-cart/<int:id>/', views.add_to_cart, name='add_cart'),
    path('cart/', views.cart, name='cart'),
    path('remove-cart/<int:id>/', views.remove_cart, name='remove_cart'),
    path('order/', views.place_order, name='order'),
    path('order-success/', views.order_success, name='order_success'),
    path('pdf-bill/<int:order_id>/', views.pdf_bill, name='pdf_bill'),
    path('feedback/', views.feedback, name='feedback'),

    # Admin
    path('admin-orders/', views.admin_orders, name='admin_orders'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('delivered/<int:id>/', views.mark_delivered, name='delivered'),
    path('upload-menu/', views.upload_menu, name='upload_menu'),
]