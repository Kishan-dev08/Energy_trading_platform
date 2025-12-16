#!/usr/bin/env python
"""
Debug script to test the buy functionality step by step
"""
import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'energy_trading.settings')
sys.path.append('/Users/kishan/Kishan Data/energy-trading-platform')
django.setup()

sys.path.append('/Users/kishan/Kishan Data/energy-trading-platform/blockchain_utils')

from blockchain_service import get_blockchain_service
from energy_trading_app.models import EnergyTrade
from django.contrib.auth.models import User

def test_buy_functionality():
    """Test buying step by step"""
    print("🧪 TESTING BUY FUNCTIONALITY - STEP BY STEP")
    print("="*60)
    
    # Step 1: Check blockchain connection
    bc_service = get_blockchain_service()
    if not bc_service.is_connected:
        print("❌ Blockchain not connected!")
        return False
    
    print("✅ Blockchain connected")
    
    # Step 2: Check current block
    current_block = bc_service.w3.eth.block_number
    print(f"📊 Current blockchain block: {current_block}")
    
    # Step 3: Get pending blockchain trades
    try:
        pending_trades = bc_service.get_pending_trades_from_blockchain()
        print(f"📋 Pending blockchain trades: {len(pending_trades)}")
        
        for i, trade in enumerate(pending_trades):
            print(f"  {i+1}. ID={trade['id']}, Type={trade['energy_type']}, Amount={trade['energy_amount']}")
    except Exception as e:
        print(f"❌ Error getting blockchain trades: {str(e)}")
        return False
    
    # Step 4: Test a simple blockchain transaction
    try:
        print("\n🧪 Testing simple blockchain interaction...")
        
        # Get testuser account
        testuser = User.objects.get(username='testuser')
        user_account = bc_service.get_user_account(testuser)
        print(f"👤 Testuser blockchain account: {user_account}")
        
        # Get energy balance
        energy_balance = bc_service.get_energy_balance(testuser)
        print(f"⚡ Testuser energy balance: {energy_balance} units")
        
        # Try to buy the first available trade
        if pending_trades:
            first_trade = pending_trades[0]
            print(f"\n🛒 Attempting to buy trade ID {first_trade['id']}")
            
            tx_hash = bc_service.buy_energy_on_blockchain(
                user=testuser,
                trade_id=first_trade['id'],
                total_price=float(first_trade['total_price'])
            )
            
            if tx_hash:
                print(f"✅ Purchase successful! TX: {tx_hash}")
                
                # Check new block
                new_block = bc_service.w3.eth.block_number
                print(f"📊 New blockchain block: {new_block}")
                
                if new_block > current_block:
                    print("✅ New block created - blockchain updated!")
                else:
                    print("⚠️ No new block yet - might be pending")
                
                return True
            else:
                print("❌ Purchase failed")
                return False
        else:
            print("⚠️ No pending trades to buy")
            return False
            
    except Exception as e:
        print(f"❌ Error during purchase test: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_buy_functionality()
    if success:
        print("\n🎉 BUY FUNCTIONALITY IS WORKING!")
        print("Check Ganache GUI for the new transaction!")
    else:
        print("\n❌ BUY FUNCTIONALITY HAS ISSUES")
        print("Need to debug further...")




