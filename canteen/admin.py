from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Food, Order, OrderItem, Feedback, Cart


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'price', 'category', 'time_slot', 'image_preview']
    list_filter = ['category', 'time_slot']
    search_fields = ['name']
    readonly_fields = ['image_preview_large']
    fields = ['name', 'price', 'category', 'image', 'image_preview_large', 'time_slot', 'is_available_today', 'is_available_yesterday']

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="border-radius:5px;" />', obj.image.url)
        return 'No Image'
    image_preview.short_description = 'Preview'

    def image_preview_large(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="200" height="200" />', obj.image.url)
        return 'No Image'
    image_preview_large.short_description = 'Image Preview'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'order_token', 'total_bill', 'status', 'order_date']
    list_filter = ['status', 'order_date']
    search_fields = ['user__username', 'order_token']
    readonly_fields = ['order_token', 'order_date']


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'food_item', 'rating', 'created_at']
    search_fields = ['user__username', 'comment']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'food_item', 'quantity', 'added_at']
    search_fields = ['user__username', 'food_item__name']


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'food_item', 'quantity', 'price_at_order']
    search_fields = ['order__order_token', 'food_item__name']