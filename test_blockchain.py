#!/usr/bin/env python
"""
Test script for blockchain integration
"""
import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'energy_trading.settings')
django.setup()

from django.contrib.auth.models import User
from blockchain_utils.blockchain_service import get_blockchain_service

def test_blockchain_connection():
    """Test blockchain connection and basic functionality"""
    print("🧪 Testing Blockchain Integration")
    print("=" * 50)
    
    # Get blockchain service
    bc_service = get_blockchain_service()
    
    if not bc_service.is_connected:
        print("❌ Failed to connect to blockchain")
        return False
    
    print("✅ Connected to blockchain successfully")
    
    # Test with first user (create if doesn't exist)
    user, created = User.objects.get_or_create(
        username='testuser',
        defaults={'email': 'test@example.com'}
    )
    
    if created:
        user.set_password('testpass123')
        user.save()
        print(f"✅ Created test user: {user.username}")
    else:
        print(f"✅ Using existing test user: {user.username}")
    
    # Get user's blockchain account
    account = bc_service.get_user_account(user)
    print(f"🔑 User blockchain account: {account}")
    
    # Get ETH balance
    eth_balance = bc_service.get_account_balance_eth(account)
    print(f"💰 ETH balance: {eth_balance} ETH")
    
    # Get energy balance (should be 0 initially)
    energy_balance = bc_service.get_energy_balance(user)
    print(f"⚡ Initial energy balance: {energy_balance} units")
    
    # Add some energy balance for testing
    print("\n🔋 Adding energy balance for testing...")
    success = bc_service.add_energy_balance(user, 50.0)
    if success:
        print("✅ Energy balance added successfully")
        
        # Check new balance
        new_energy_balance = bc_service.get_energy_balance(user)
        print(f"⚡ New energy balance: {new_energy_balance} units")
    else:
        print("❌ Failed to add energy balance")
    
    # Test creating a trade
    print("\n🔄 Creating a test trade...")
    tx_hash = bc_service.create_trade_on_blockchain(
        user=user,
        energy_type="Solar",
        energy_amount=10.0,
        price_per_unit=0.1  # 0.1 ETH per unit
    )
    
    if tx_hash:
        print(f"✅ Trade created successfully: {tx_hash}")
    else:
        print("❌ Failed to create trade")
    
    # Get pending trades
    print("\n📋 Getting pending trades...")
    pending_trades = bc_service.get_pending_trades_from_blockchain()
    print(f"📊 Found {len(pending_trades)} pending trades")
    
    for i, trade in enumerate(pending_trades):
        print(f"  Trade {i+1}:")
        print(f"    ID: {trade['id']}")
        print(f"    Type: {trade['energy_type']}")
        print(f"    Amount: {trade['energy_amount']} units")
        print(f"    Price: {trade['price_per_unit']} ETH per unit")
        print(f"    Total: {trade['total_price']} ETH")
        print(f"    Supplier: {trade['supplier']}")
    
    print("\n🎉 Blockchain integration test completed!")
    return True

if __name__ == "__main__":
    test_blockchain_connection()




