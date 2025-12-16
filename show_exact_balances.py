#!/usr/bin/env python
"""
Show exact ETH balances with gas costs - Perfect for presentations
"""
from web3 import Web3
import sys

def show_balances():
    print("💰 EXACT ETH BALANCES - BLOCKCHAIN PRECISION")
    print("="*60)
    
    w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))
    
    if not w3.is_connected():
        print("❌ Not connected to Ganache")
        return
    
    accounts = w3.eth.accounts
    total_gas_used = 0
    
    for i, account in enumerate(accounts[:5]):
        balance_wei = w3.eth.get_balance(account)
        balance_eth = w3.from_wei(balance_wei, 'ether')
        
        print(f"🔑 Account {i}: {account}")
        print(f"   Balance: {balance_eth:.10f} ETH")
        
        if balance_eth < 100:
            used = 100 - float(balance_eth)
            total_gas_used += used
            print(f"   Gas Used: {used:.10f} ETH (${used*2000:.4f} USD)")
            print(f"   Status: 🔥 ACTIVE (has made transactions)")
        else:
            print(f"   Gas Used: 0.0000000000 ETH")
            print(f"   Status: 💤 UNUSED")
        
        print("-" * 50)
    
    print(f"📊 SUMMARY:")
    print(f"Total Gas Consumed: {total_gas_used:.10f} ETH")
    print(f"USD Value of Gas: ${total_gas_used*2000:.4f}")
    print(f"Ganache Display: Rounds to 2 decimals (100.00)")
    print(f"Actual Precision: 18 decimal places")
    print("="*60)

if __name__ == "__main__":
    show_balances()




