from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile, EnergyTrade

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user

class EnergyTradeForm(forms.ModelForm):
    class Meta:
        model = EnergyTrade
        fields = ['energy_type', 'energy_amount', 'price_per_unit']
        widgets = {
            'energy_type': forms.Select(attrs={'class': 'form-control'}),
            'energy_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'price_per_unit': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
        }
    
    def clean_energy_amount(self):
        energy_amount = self.cleaned_data.get('energy_amount')
        if energy_amount and energy_amount <= 0:
            raise forms.ValidationError('Energy amount must be greater than 0.')
        return energy_amount
    
    def clean_price_per_unit(self):
        price_per_unit = self.cleaned_data.get('price_per_unit')
        if price_per_unit and price_per_unit <= 0:
            raise forms.ValidationError('Price per unit must be greater than 0.')
        return price_per_unit

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['wallet_address', 'is_supplier', 'is_buyer']
        widgets = {
            'wallet_address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your wallet address'}),
            'is_supplier': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_buyer': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def clean_wallet_address(self):
        wallet_address = self.cleaned_data.get('wallet_address')
        if wallet_address and len(wallet_address) != 42:
            raise forms.ValidationError('Wallet address must be 42 characters long (including 0x prefix).')
        return wallet_address




