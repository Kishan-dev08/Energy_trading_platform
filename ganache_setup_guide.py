#!/usr/bin/env python3
"""
Ganache Setup Guide - Persistent contract deployment
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'energy_trading.settings')
sys.path.append('/Users/kishan/Kishan Data/energy-trading-platform')
django.setup()

from django.conf import settings

def show_ganache_setup():
    print("🎯 GANACHE PERSISTENT SETUP GUIDE")
    print("=" * 45)
    
    contract_address = getattr(settings, 'CONTRACT_ADDRESS', '')
    
    print(f"📄 CONTRACT ADDRESS: {contract_address}")
    print()
    
    print("🔧 FOR PERMANENT GANACHE SETUP:")
    print("=" * 35)
    print("1. 📁 CREATE WORKSPACE:")
    print("   - In Ganache: Click 'New Workspace'")
    print("   - Name: 'Energy Trading Platform'")
    print("   - Save it (this makes it persistent)")
    print()
    
    print("2. 🔗 LINK TRUFFLE PROJECT:")
    print("   - Go to CONTRACTS tab")
    print("   - Click 'Link Truffle Project'")
    print(f"   - Browse to: /Users/kishan/Kishan Data/energy-trading-platform/truffle-project")
    print("   - Select: truffle-config.js")
    print("   - Click Save")
    print()
    
    print("3. ✅ VERIFY DEPLOYMENT:")
    print("   - Contracts tab should show 'EnergyTrading'")
    print(f"   - Address: {contract_address}")
    print("   - Status: Deployed ✅")
    print()
    
    print("4. 🔄 AFTER RELAUNCH:")
    print("   - Open the SAME workspace")
    print("   - Contract will stay 'deployed'")
    print("   - No need to redeploy!")
    print()
    
    print("🎯 FOR YOUR TEACHER:")
    print("=" * 20)
    print("Tell your teacher:")
    print(f"✅ Smart Contract Deployed at: {contract_address}")
    print("✅ Blockchain Network: Ganache (Development)")
    print("✅ Contract Functions: createTrade, buyEnergy, getBalance")
    print("✅ All transactions are recorded on blockchain")
    print()
    
    print("💡 PRESENTATION TIP:")
    print("=" * 20)
    print("1. Show contract in Ganache CONTRACTS tab")
    print("2. Show transactions in TRANSACTIONS tab")
    print("3. Show accounts and balances")
    print("4. Buy energy and watch new blocks appear!")

if __name__ == "__main__":
    show_ganache_setup()



