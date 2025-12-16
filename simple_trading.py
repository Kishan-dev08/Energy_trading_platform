#!/usr/bin/env python3
"""
Simple ETH Trading System - Direct transfers between Ganache accounts
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'energy_trading.settings')
sys.path.append('/Users/kishan/Kishan Data/energy-trading-platform')
django.setup()
sys.path.append('/Users/kishan/Kishan Data/energy-trading-platform/blockchain_utils')

from django.contrib.auth.models import User
from energy_trading_app.models import EnergyTrade
from blockchain_service import get_blockchain_service
from decimal import Decimal

def create_simple_energy_trades():
    """Create simple energy trades with direct ETH transfers"""
    print("⚡ CREATING SIMPLE ETH ENERGY TRADES")
    print("=" * 40)
    
    # Clear existing trades
    EnergyTrade.objects.all().delete()
    print("🗑️  Cleared old trades")
    
    # Simple energy offers - direct ETH amounts
    energy_offers = [
        {'seller': 'account_1', 'energy_type': 'solar', 'amount': 10, 'price_eth': 1.0},
        {'seller': 'account_2', 'energy_type': 'wind', 'amount': 15, 'price_eth': 2.0},  
        {'seller': 'account_5', 'energy_type': 'hydro', 'amount': 8, 'price_eth': 1.5},
        {'seller': 'account_6', 'energy_type': 'nuclear', 'amount': 20, 'price_eth': 3.0},
    ]
    
    for offer in energy_offers:
        try:
            seller = User.objects.get(username=offer['seller'])
            
            # Create simple trade
            trade = EnergyTrade.objects.create(
                supplier=seller,
                energy_type=offer['energy_type'],
                energy_amount=Decimal(str(offer['amount'])),
                price_per_unit=Decimal(str(offer['price_eth'] / offer['amount'])),
                total_price=Decimal(str(offer['price_eth'])),
                status='pending'
            )
            
            print(f"✅ {offer['seller']}: {offer['amount']} {offer['energy_type']} for {offer['price_eth']} ETH")
            
        except User.DoesNotExist:
            print(f"❌ User {offer['seller']} not found")
    
    print(f"\n🎉 SIMPLE TRADING SETUP COMPLETE!")
    print(f"📝 Now users can:")
    print(f"   🛒 Buy energy → Direct ETH transfer to seller")
    print(f"   📊 See real balance changes in Ganache")
    print(f"   ⛓️  Generate new blocks for each transaction")

if __name__ == "__main__":
    create_simple_energy_trades()



