# canteen/models.py

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# --- Category Model ---
class Category(models.Model):
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

# --- Food Item Model ---
class Food(models.Model):
    TIME_CHOICES = [
        ('Breakfast', 'Breakfast'),
        ('Lunch', 'Lunch'),
        ('Dinner', 'Dinner'),
    ]
    time_slot = models.CharField(max_length=20, choices=TIME_CHOICES)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=6, decimal_places=2)
    image = models.ImageField(upload_to='food/', blank=True, null=True)
    
    # Menu Upload (Admin feature)
    is_available_today = models.BooleanField(default=True)
    is_available_yesterday = models.BooleanField(default=False) 

    def __str__(self):
        return self.name

# --- Cart Model ---
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    food_item = models.ForeignKey(Food, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return self.food_item.price * self.quantity

    def __str__(self):
        return f"{self.food_item.name} x {self.quantity} for {self.user.username}"
    
    class Meta:
        unique_together = ('user', 'food_item') # Prevent duplicate items in cart for same user

# --- Order Model ---
class Order(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order_date = models.DateTimeField(auto_now_add=True)
    total_bill = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending')
    
    # Generate Token feature
    order_token = models.CharField(max_length=10, unique=True, blank=True, null=True) 

    def save(self, *args, **kwargs):
        if not self.order_token:
            # Simple token generation (can be improved)
            self.order_token = str(timezone.now().timestamp()).replace('.', '')[-10:] 
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order {self.id} by {self.user.username}"

# --- Order Item (Detail) Model ---
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    food_item = models.ForeignKey(Food, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price_at_order = models.DecimalField(max_digits=6, decimal_places=2) # Price when ordered

    def subtotal(self):
        return self.quantity * self.price_at_order

    def __str__(self):
        return f"{self.food_item.name} in Order {self.order.id}"

# --- Feedback Model ---
class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    food_item = models.ForeignKey(Food, on_delete=models.SET_NULL, null=True, blank=True)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    image = models.ImageField(upload_to='feedback/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Rating {self.rating} by {self.user.username if self.user else 'Anon'}"