#!/usr/bin/env python3
"""
Ganache Authentication System - Connect Django to Ganache accounts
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
from energy_trading_app.models import UserProfile
from blockchain_service import get_blockchain_service

def setup_ganache_users():
    """Create Django users linked to Ganache accounts"""
    print("🔗 SETTING UP GANACHE AUTHENTICATION")
    print("=" * 40)
    
    # Clear existing users and profiles (except admin)
    User.objects.filter(is_superuser=False).delete()
    UserProfile.objects.all().delete()
    
    # Get Ganache accounts
    bc_service = get_blockchain_service()
    if not bc_service.is_connected:
        print("❌ Cannot connect to Ganache!")
        return
    
    accounts = bc_service.w3.eth.accounts[:10]  # First 10 accounts
    
    print(f"Found {len(accounts)} Ganache accounts")
    
    for i, address in enumerate(accounts):
        # Get ETH balance
        balance_wei = bc_service.w3.eth.get_balance(address)
        balance_eth = bc_service.w3.from_wei(balance_wei, 'ether')
        
        # Create Django user
        username = f"account_{i+1}"
        user = User.objects.create_user(
            username=username,
            email=f"{username}@ganache.local",
            password="ganache123",  # Simple password for all
            first_name=f"Account",
            last_name=f"{i+1}"
        )
        
        # Update the auto-created profile with Ganache address  
        profile = user.userprofile
        profile.wallet_address = address
        profile.is_supplier = True  # All users can buy and sell
        profile.is_buyer = True
        profile.save()
        
        print(f"✅ {username}: {address[:10]}...{address[-8:]} ({balance_eth:.2f} ETH)")
    
    print(f"\n🎉 GANACHE AUTHENTICATION SETUP COMPLETE!")
    print(f"   Users: account_1 to account_10")
    print(f"   Password: ganache123 (for all)")
    print(f"   Each user linked to Ganache address")
    print(f"   Real ETH balances displayed")

if __name__ == "__main__":
    setup_ganache_users()
