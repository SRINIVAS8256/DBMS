"""
Django forms for user input
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Product, Category, Review


class UserRegistrationForm(UserCreationForm):
    """User registration form"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    phone = forms.CharField(max_length=20, required=False)
    address = forms.CharField(widget=forms.Textarea, required=False)
    city = forms.CharField(max_length=50, required=False)
    state = forms.CharField(max_length=50, required=False)
    zip_code = forms.CharField(max_length=10, required=False)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2',
                  'phone', 'address', 'city', 'state', 'zip_code']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Assign CUSTOMER role by default
            from .models import Role, UserRole
            customer_role, _ = Role.objects.get_or_create(role_name='CUSTOMER')
            UserRole.objects.create(user=user, role=customer_role)
        return user


class ProductForm(forms.ModelForm):
    """Product creation/edit form"""
    class Meta:
        model = Product
        fields = ['product_name', 'product_description', 'category', 'price', 
                  'discount_percent', 'image', 'image_url', 'sku']
        widgets = {
            'product_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Product Name'}),
            'product_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Product Description'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Price'}),
            'discount_percent': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Discount %'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'image_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'Or paste image URL'}),
            'sku': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'SKU (unique code)'}),
        }


class ReviewForm(forms.ModelForm):
    """Product review form"""
    class Meta:
        model = Review
        fields = ['rating', 'review_text']
        widgets = {
            'review_text': forms.Textarea(attrs={'rows': 4}),
            'rating': forms.Select(choices=[(i, i) for i in range(1, 6)]),
        }





