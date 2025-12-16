# canteen/forms.py

from django import forms
from django.contrib.auth.models import User
from .models import Food, Feedback, Category


class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )


class RegisterForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )


# --- Food Item Form (For Admin) ---
class FoodItemForm(forms.ModelForm):
    class Meta:
        model = Food
        fields = ['category', 'name', 'description', 'price', 'image', 'time_slot']


# --- Feedback Form (For User) ---
class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['food_item', 'rating', 'comment'] 
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4}),
        }


# --- Menu Upload Form (For Admin) ---
class MenuUploadForm(forms.Form):
    name = forms.CharField(max_length=200)
    price = forms.DecimalField(max_digits=6, decimal_places=2)
    category = forms.ModelChoiceField(queryset=Category.objects.all())
    image = forms.ImageField()
    time_slot = forms.ChoiceField(choices=[
        ('Breakfast', 'Breakfast'),
        ('Lunch', 'Lunch'),
        ('Dinner', 'Dinner'),
    ])
    description = forms.CharField(widget=forms.Textarea(attrs={'rows': 4}))