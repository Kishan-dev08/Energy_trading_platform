#!/usr/bin/env python
"""
Script to create 10 test energy trades for demonstration
"""

import os
import sys
import django
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'energy_trading.settings')
sys.path.append('/Users/kishan/Kishan Data/energy-trading-platform')
django.setup()

from django.contrib.auth.models import User
from energy_trading_app.models import EnergyTrade, UserProfile

def create_test_trades():
    print("🏭 Creating 10 Test Energy Trades...")
    print("=" * 50)
    
    # Get or create test supplier users
    suppliers = []
    supplier_data = [
        ("solar_supplier", "SolarSupp123", "Solar Power Co."),
        ("wind_supplier", "WindSupp123", "Wind Energy Ltd."),
        ("hydro_supplier", "HydroSupp123", "Hydro Power Inc."),
        ("bio_supplier", "BioSupp123", "Bio Energy Corp."),
        ("thermal_supplier", "ThermalSupp123", "Thermal Energy LLC."),
    ]
    
    for username, password, company in supplier_data:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': f'{username}@energy.com',
                'first_name': company.split()[0],
                'last_name': 'Supplier'
            }
        )
        if created:
            user.set_password(password)
            user.save()
            print(f"✅ Created supplier: {username}")
        
        # Ensure UserProfile exists
        profile, created = UserProfile.objects.get_or_create(user=user)
        if created:
            profile.energy_balance = 1000  # Give suppliers energy to sell
            profile.save()
        
        suppliers.append(user)
    
    # Test trade data (using valid energy type choices)
    test_trades = [
        {
            'supplier': suppliers[0],  # solar_supplier
            'energy_type': 'solar',
            'energy_amount': Decimal('50.0'),
            'price_per_unit': Decimal('0.15'),
            'description': 'Premium solar energy from rooftop panels'
        },
        {
            'supplier': suppliers[1],  # wind_supplier
            'energy_type': 'wind',
            'energy_amount': Decimal('100.0'),
            'price_per_unit': Decimal('0.12'),
            'description': 'Clean wind energy from offshore turbines'
        },
        {
            'supplier': suppliers[2],  # hydro_supplier
            'energy_type': 'hydro',
            'energy_amount': Decimal('75.0'),
            'price_per_unit': Decimal('0.10'),
            'description': 'Sustainable hydroelectric power'
        },
        {
            'supplier': suppliers[0],  # solar_supplier
            'energy_type': 'solar',
            'energy_amount': Decimal('25.0'),
            'price_per_unit': Decimal('0.18'),
            'description': 'High-efficiency solar panels'
        },
        {
            'supplier': suppliers[3],  # bio_supplier
            'energy_type': 'nuclear',
            'energy_amount': Decimal('200.0'),
            'price_per_unit': Decimal('0.08'),
            'description': 'Clean nuclear energy'
        },
        {
            'supplier': suppliers[1],  # wind_supplier
            'energy_type': 'wind',
            'energy_amount': Decimal('150.0'),
            'price_per_unit': Decimal('0.11'),
            'description': 'Onshore wind farm energy'
        },
        {
            'supplier': suppliers[4],  # thermal_supplier
            'energy_type': 'fossil',
            'energy_amount': Decimal('80.0'),
            'price_per_unit': Decimal('0.14'),
            'description': 'Natural gas energy'
        },
        {
            'supplier': suppliers[2],  # hydro_supplier
            'energy_type': 'hydro',
            'energy_amount': Decimal('120.0'),
            'price_per_unit': Decimal('0.09'),
            'description': 'River-based hydroelectric power'
        },
        {
            'supplier': suppliers[3],  # bio_supplier
            'energy_type': 'nuclear',
            'energy_amount': Decimal('60.0'),
            'price_per_unit': Decimal('0.13'),
            'description': 'Advanced nuclear reactor'
        },
        {
            'supplier': suppliers[0],  # solar_supplier
            'energy_type': 'solar',
            'energy_amount': Decimal('300.0'),
            'price_per_unit': Decimal('0.16'),
            'description': 'Large-scale solar farm output'
        }
    ]
    
    # Create trades
    for i, trade_data in enumerate(test_trades, 1):
        total_price = trade_data['energy_amount'] * trade_data['price_per_unit']
        
        trade = EnergyTrade.objects.create(
            supplier=trade_data['supplier'],
            energy_type=trade_data['energy_type'],
            energy_amount=trade_data['energy_amount'],
            price_per_unit=trade_data['price_per_unit'],
            total_price=total_price,
            status='pending'
        )
        
        print(f"📋 Trade {i:2d}: {trade.energy_amount:6.1f} units of {trade.energy_type:8s} @ ${trade.price_per_unit:5.2f}/unit = ${total_price:6.2f} total")
        print(f"         Supplier: {trade.supplier.username:15s} | {trade_data['description']}")
        print()
    
    print("✅ Successfully created 10 test energy trades!")
    print("\n🎯 Now you can test buying these different energy types!")
    print("\n📊 Summary by Energy Type:")
    
    # Summary
    from django.db.models import Sum, Count
    summary = EnergyTrade.objects.filter(status='pending').values('energy_type').annotate(
        total_units=Sum('energy_amount'),
        trade_count=Count('id'),
        avg_price=Sum('total_price')/Sum('energy_amount')
    ).order_by('energy_type')
    
    for item in summary:
        print(f"   {item['energy_type']:10s}: {item['trade_count']} trades, {item['total_units']:6.1f} units, avg ${item['avg_price']:.3f}/unit")

if __name__ == "__main__":
    create_test_trades()
