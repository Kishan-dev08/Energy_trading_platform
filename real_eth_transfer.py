#!/usr/bin/env python3
"""
Real ETH Transfer - Actually transfer ETH between Ganache accounts
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'energy_trading.settings')
sys.path.append('/Users/kishan/Kishan Data/energy-trading-platform')
django.setup()
sys.path.append('/Users/kishan/Kishan Data/energy-trading-platform/blockchain_utils')

from blockchain_service import get_blockchain_service

def transfer_eth_real(from_address, to_address, amount_eth):
    """Actually transfer ETH between Ganache accounts"""
    print(f"💸 REAL ETH TRANSFER")
    print(f"From: {from_address[:10]}...{from_address[-8:]}")
    print(f"To: {to_address[:10]}...{to_address[-8:]}")
    print(f"Amount: {amount_eth} ETH")
    
    try:
        bc_service = get_blockchain_service()
        if not bc_service.is_connected:
            print("❌ Not connected to blockchain")
            return None
        
        # Get balances before
        from_balance_before = bc_service.w3.eth.get_balance(from_address)
        to_balance_before = bc_service.w3.eth.get_balance(to_address)
        
        print(f"Before:")
        print(f"  From: {bc_service.w3.from_wei(from_balance_before, 'ether')} ETH")
        print(f"  To: {bc_service.w3.from_wei(to_balance_before, 'ether')} ETH")
        
        # Create transaction
        transaction = {
            'from': from_address,
            'to': to_address,
            'value': bc_service.w3.to_wei(amount_eth, 'ether'),
            'gas': 21000,
            'gasPrice': bc_service.w3.to_wei('10', 'gwei'),
            'nonce': bc_service.w3.eth.get_transaction_count(from_address),
        }
        
        # For Ganache, we can use unlocked accounts
        # This works because Ganache accounts are unlocked by default
        tx_hash = bc_service.w3.eth.send_transaction(transaction)
        
        # Wait for transaction to be mined
        receipt = bc_service.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        # Get balances after
        from_balance_after = bc_service.w3.eth.get_balance(from_address)
        to_balance_after = bc_service.w3.eth.get_balance(to_address)
        
        print(f"After:")
        print(f"  From: {bc_service.w3.from_wei(from_balance_after, 'ether')} ETH")
        print(f"  To: {bc_service.w3.from_wei(to_balance_after, 'ether')} ETH")
        print(f"✅ Transaction: {tx_hash.hex()}")
        print(f"⛓️  Block: {receipt.blockNumber}")
        
        return tx_hash.hex()
        
    except Exception as e:
        print(f"❌ Transfer failed: {str(e)}")
        return None

def test_real_transfer():
    """Test real ETH transfer between accounts"""
    bc_service = get_blockchain_service()
    accounts = bc_service.w3.eth.accounts
    
    # Test transfer 0.1 ETH from account 0 to account 1
    if len(accounts) >= 2:
        result = transfer_eth_real(accounts[0], accounts[1], 0.1)
        return result is not None
    return False

if __name__ == "__main__":
    test_real_transfer()
