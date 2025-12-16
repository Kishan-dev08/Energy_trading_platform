from django.contrib import admin
from .models import UserProfile, EnergyTrade, EnergyTransaction, EnergyContract

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'wallet_address', 'energy_balance', 'is_supplier', 'is_buyer', 'created_at')
    list_filter = ('is_supplier', 'is_buyer', 'created_at')
    search_fields = ('user__username', 'user__email', 'wallet_address')

@admin.register(EnergyTrade)
class EnergyTradeAdmin(admin.ModelAdmin):
    list_display = ('energy_type', 'energy_amount', 'price_per_unit', 'total_price', 'supplier', 'buyer', 'status', 'created_at')
    list_filter = ('energy_type', 'status', 'created_at')
    search_fields = ('supplier__username', 'buyer__username', 'energy_type')
    readonly_fields = ('total_price', 'created_at', 'updated_at', 'completed_at')

@admin.register(EnergyTransaction)
class EnergyTransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'transaction_type', 'energy_amount', 'price', 'created_at')
    list_filter = ('transaction_type', 'created_at')
    search_fields = ('user__username', 'transaction_type')

@admin.register(EnergyContract)
class EnergyContractAdmin(admin.ModelAdmin):
    list_display = ('contract_name', 'contract_address', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('contract_name', 'contract_address')
