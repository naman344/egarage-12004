from django import forms
from .models import Garage, Service, Booking
from accounts.models import User


class GarageForm(forms.ModelForm):
    class Meta:
        model = Garage
        fields = ['name', 'location', 'contact', 'provider']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Garage Name'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City, State'}),
            'contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 XXXXX XXXXX'}),
            'provider': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['provider'].queryset = User.objects.filter(role='provider')
        self.fields['provider'].required = False
        self.fields['provider'].empty_label = '-- No Provider --'


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['name', 'price', 'garage']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Service Name'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Price in Rs.'}),
            'garage': forms.Select(attrs={'class': 'form-select'}),
        }


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['date']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class PaymentForm(forms.Form):
    card_number = forms.CharField(
        max_length=19,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '1234 5678 9012 3456', 'maxlength': '19'})
    )
    card_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Name on Card'})
    )
    expiry = forms.CharField(
        max_length=5,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'MM/YY', 'maxlength': '5'})
    )
    cvv = forms.CharField(
        max_length=4,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '***', 'maxlength': '4'})
    )

    def clean_card_number(self):
        num = self.cleaned_data['card_number'].replace(' ', '')
        if len(num) < 16 or not num.isdigit():
            raise forms.ValidationError('Enter a valid 16-digit card number.')
        return num
