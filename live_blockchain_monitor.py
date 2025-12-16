#!/usr/bin/env python
"""
Live Blockchain Transaction Monitor - Perfect for Class Presentations
Shows real-time decoded blockchain transactions in a beautiful format
"""
import os
import sys
import django
import time
from datetime import datetime

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'energy_trading.settings')
sys.path.append('/Users/kishan/Kishan Data/energy-trading-platform')
django.setup()

sys.path.append('/Users/kishan/Kishan Data/energy-trading-platform/blockchain_utils')

from blockchain_service import get_blockchain_service
from web3 import Web3

class BlockchainMonitor:
    def __init__(self):
        self.bc_service = get_blockchain_service()
        self.w3 = self.bc_service.w3
        self.last_block = 0
        
    def print_header(self):
        print("\n" + "="*80)
        print("🚀 LIVE BLOCKCHAIN MONITOR - ENERGY TRADING PLATFORM")
        print("="*80)
        print(f"📡 Connected to: {self.bc_service.w3.provider.endpoint_uri}")
        print(f"📄 Contract: {self.bc_service.contract.address}")
        print(f"⏰ Started: {datetime.now().strftime('%H:%M:%S')}")
        print("="*80)
        print("💡 CREATE ENERGY TRADES ON YOUR WEBSITE TO SEE LIVE UPDATES!")
        print("="*80)
        
    def decode_transaction_data(self, tx):
        """Decode transaction input data to readable format"""
        try:
            if not tx.input or len(tx.input) <= 10:
                return "Simple Transaction", {}
                
            # Get function signature
            method_sig = tx.input[:10]
            
            # Try to decode using contract ABI
            try:
                decoded = self.bc_service.contract.decode_function_input(tx.input)
                function_obj = decoded[0]
                inputs = decoded[1]
                
                function_name = function_obj.function_identifier
                
                # Format parameters nicely
                formatted_params = {}
                for param, value in inputs.items():
                    if param == '_energyType':
                        formatted_params['Energy Type'] = value
                    elif param == '_energyAmount':
                        formatted_params['Energy Amount'] = f"{value/100:.2f} units"
                    elif param == '_pricePerUnit':
                        formatted_params['Price Per Unit'] = f"{self.w3.from_wei(value, 'ether'):.4f} ETH"
                    elif param == '_tradeId':
                        formatted_params['Trade ID'] = value
                    elif param == '_user':
                        formatted_params['User'] = value
                    elif param == '_amount':
                        formatted_params['Amount'] = f"{value/100:.2f} units"
                    else:
                        formatted_params[param] = value
                        
                return function_name, formatted_params
                
            except Exception as e:
                # Fallback to manual decoding
                if tx.value > 0:
                    return "buyEnergy", {"Payment": f"{self.w3.from_wei(tx.value, 'ether'):.4f} ETH"}
                else:
                    return "Contract Call", {"Method": method_sig}
                    
        except Exception as e:
            return "Unknown", {"Error": str(e)}
    
    def format_transaction(self, tx, block_number, tx_index):
        """Format transaction for beautiful display"""
        function_name, params = self.decode_transaction_data(tx)
        
        # Get emoji for function type
        if function_name == "createTrade":
            emoji = "🏭"
            action = "ENERGY TRADE CREATED"
        elif function_name == "buyEnergy":
            emoji = "💰"
            action = "ENERGY PURCHASED"
        elif function_name == "addEnergyBalance":
            emoji = "⚡"
            action = "ENERGY BALANCE ADDED"
        else:
            emoji = "🔧"
            action = "CONTRACT INTERACTION"
        
        print(f"\n{emoji} {action}")
        print(f"┌─ Block: #{block_number} | Transaction: #{tx_index + 1}")
        print(f"├─ Hash: {tx.hash.hex()}")
        print(f"├─ From: {tx['from']}")
        print(f"├─ Function: {function_name}")
        
        if params:
            print(f"├─ Parameters:")
            for param, value in params.items():
                print(f"│  └─ {param}: {value}")
        
        if tx.value > 0:
            print(f"├─ ETH Sent: {self.w3.from_wei(tx.value, 'ether'):.4f} ETH")
            
        print(f"├─ Gas Used: {tx.gas:,}")
        print(f"└─ Time: {datetime.now().strftime('%H:%M:%S')}")
        print("─" * 60)
    
    def monitor_new_blocks(self):
        """Monitor for new blocks and transactions"""
        current_block = self.w3.eth.block_number
        
        if current_block > self.last_block:
            for block_num in range(self.last_block + 1, current_block + 1):
                try:
                    block = self.w3.eth.get_block(block_num, full_transactions=True)
                    
                    # Check for contract transactions
                    contract_txs = []
                    for tx in block.transactions:
                        if (tx.to and 
                            tx.to.lower() == self.bc_service.contract.address.lower()):
                            contract_txs.append(tx)
                    
                    if contract_txs:
                        print(f"\n🆕 NEW BLOCK #{block_num} - {len(contract_txs)} ENERGY TRANSACTION(S)")
                        
                        for i, tx in enumerate(contract_txs):
                            self.format_transaction(tx, block_num, i)
                            
                except Exception as e:
                    print(f"Error processing block {block_num}: {e}")
            
            self.last_block = current_block
    
    def run_monitor(self):
        """Run the live monitor"""
        if not self.bc_service.is_connected:
            print("❌ Not connected to blockchain!")
            return
            
        self.print_header()
        self.last_block = self.w3.eth.block_number
        
        print(f"👀 Watching for new transactions...")
        
        try:
            while True:
                self.monitor_new_blocks()
                time.sleep(2)  # Check every 2 seconds
                
        except KeyboardInterrupt:
            print(f"\n\n📊 MONITORING STOPPED")
            print("="*80)
            print("🎉 Thank you for using the Live Blockchain Monitor!")
            print("="*80)

if __name__ == "__main__":
    monitor = BlockchainMonitor()
    monitor.run_monitor()




