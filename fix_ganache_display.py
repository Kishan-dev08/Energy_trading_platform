#!/usr/bin/env python
"""
Simple script to show readable blockchain transactions for presentation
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
from web3 import Web3

def show_readable_transactions():
    """Show the last 10 transactions in a readable format"""
    print("🔍 BLOCKCHAIN TRANSACTION VIEWER - FOR PRESENTATION")
    print("=" * 60)
    
    bc_service = get_blockchain_service()
    if not bc_service.is_connected:
        print("❌ Not connected to blockchain")
        return
    
    w3 = bc_service.w3
    latest_block = w3.eth.block_number
    
    print(f"📊 Latest Block: {latest_block}")
    print(f"🔗 Contract Address: {bc_service.contract.address}")
    print("=" * 60)
    
    # Get recent blocks with transactions
    transactions_found = 0
    for block_num in range(max(0, latest_block - 10), latest_block + 1):
        try:
            block = w3.eth.get_block(block_num, full_transactions=True)
            
            for tx in block.transactions:
                if tx.to and tx.to.lower() == bc_service.contract.address.lower():
                    transactions_found += 1
                    
                    print(f"\n🔄 TRANSACTION #{transactions_found}")
                    print(f"Block: {block_num}")
                    print(f"Hash: {tx.hash.hex()}")
                    print(f"From: {tx['from']}")
                    print(f"Gas Used: {tx.gas:,}")
                    
                    # Try to decode the transaction
                    try:
                        # Get transaction receipt for more info
                        receipt = w3.eth.get_transaction_receipt(tx.hash)
                        
                        # Decode input data
                        if tx.input and len(tx.input) > 10:
                            method_id = tx.input[:10]
                            
                            # Common method signatures
                            methods = {
                                '0x1234abcd': 'createTrade',
                                '0x96a0b70e': 'buyEnergy',
                                '0xa9cc4718': 'addEnergyBalance'
                            }
                            
                            # Try to identify the method
                            if len(tx.input) > 100:  # Has parameters
                                if 'Solar' in str(tx.input) or 'Wind' in str(tx.input):
                                    print(f"📝 Function: createTrade (Energy Trade Creation)")
                                elif tx.value > 0:
                                    print(f"📝 Function: buyEnergy (Energy Purchase)")
                                    print(f"💰 Value: {w3.from_wei(tx.value, 'ether')} ETH")
                                else:
                                    print(f"📝 Function: Contract Interaction")
                            else:
                                print(f"📝 Function: Simple Transaction")
                        
                        # Show events if any
                        if receipt.logs:
                            print(f"📋 Events: {len(receipt.logs)} event(s) emitted")
                            
                    except Exception as e:
                        print(f"📝 Function: Contract Call (raw data)")
                    
                    print("-" * 40)
        
        except Exception as e:
            continue
    
    if transactions_found == 0:
        print("ℹ️  No contract transactions found in recent blocks")
        print("💡 Create a trade on your website to see transactions here!")
    
    print(f"\n✅ Found {transactions_found} contract transactions")
    print("=" * 60)

if __name__ == "__main__":
    show_readable_transactions()




