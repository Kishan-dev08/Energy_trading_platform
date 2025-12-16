#!/usr/bin/env python
"""
Ganache Setup Script - Run this every time you start/restart Ganache
This will ensure your contract is always properly deployed and connected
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
from django.conf import settings

def check_and_deploy():
    """Check if contract exists, deploy if needed"""
    print("🔧 GANACHE SETUP - CHECKING CONTRACT STATUS")
    print("="*60)
    
    # Connect to Ganache
    try:
        w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))
        if not w3.is_connected():
            print("❌ Cannot connect to Ganache!")
            print("💡 Make sure Ganache is running on port 7545")
            return False
        
        print(f"✅ Connected to Ganache")
        print(f"📊 Current block: {w3.eth.block_number}")
        print(f"💰 Available accounts: {len(w3.eth.accounts)}")
        
        # Check if contract exists at the address
        contract_address = settings.CONTRACT_ADDRESS
        
        if contract_address:
            code = w3.eth.get_code(contract_address)
            if len(code) > 2:  # Contract exists (has bytecode)
                print(f"✅ Contract found at: {contract_address}")
                print(f"📝 Contract has bytecode (deployed)")
                
                # Test a simple call to verify it's working
                try:
                    bc_service = get_blockchain_service()
                    if bc_service.is_connected:
                        # Try to call a view function
                        next_trade_id = bc_service.contract.functions.nextTradeId().call()
                        print(f"🔢 Next trade ID: {next_trade_id}")
                        print(f"✅ Contract is fully functional!")
                        return True
                except Exception as e:
                    print(f"⚠️ Contract exists but may have issues: {str(e)}")
                    
            else:
                print(f"❌ No contract found at: {contract_address}")
                print(f"🔄 Need to deploy contract...")
                return deploy_contract(w3)
        else:
            print(f"❌ No contract address in settings")
            print(f"🔄 Need to deploy contract...")
            return deploy_contract(w3)
            
    except Exception as e:
        print(f"❌ Error checking contract: {str(e)}")
        return False

def deploy_contract(w3):
    """Deploy the contract"""
    print("\n🚀 DEPLOYING CONTRACT...")
    print("-"*40)
    
    try:
        # Import and run deployment
        os.system("python deploy_smart_contract.py")
        print("✅ Contract deployment completed!")
        return True
    except Exception as e:
        print(f"❌ Deployment failed: {str(e)}")
        return False

def setup_truffle_integration():
    """Setup Truffle project integration"""
    print("\n🔗 SETTING UP TRUFFLE INTEGRATION...")
    print("-"*40)
    
    truffle_path = "/Users/kishan/Kishan Data/energy-trading-platform/truffle-project"
    
    if os.path.exists(truffle_path):
        print(f"✅ Truffle project exists at: {truffle_path}")
        print(f"📋 To link in Ganache:")
        print(f"   1. Go to CONTRACTS tab")
        print(f"   2. Click 'Link Truffle Project'")
        print(f"   3. Select: {truffle_path}")
        print(f"   4. Choose 'truffle-config.js'")
        return True
    else:
        print(f"❌ Truffle project not found")
        return False

def main():
    """Main setup function"""
    print("🎯 GANACHE COMPLETE SETUP")
    print("="*60)
    
    # Step 1: Check/Deploy Contract
    contract_ok = check_and_deploy()
    
    # Step 2: Setup Truffle Integration
    truffle_ok = setup_truffle_integration()
    
    # Summary
    print("\n📋 SETUP SUMMARY")
    print("="*60)
    print(f"Contract Status: {'✅ Ready' if contract_ok else '❌ Failed'}")
    print(f"Truffle Integration: {'✅ Ready' if truffle_ok else '❌ Failed'}")
    
    if contract_ok:
        print(f"\n🎉 YOUR GANACHE IS READY!")
        print(f"📄 Contract Address: {settings.CONTRACT_ADDRESS}")
        print(f"🌐 Website: http://127.0.0.1:8000/")
        print(f"🔗 Blockchain Explorer: http://127.0.0.1:8000/blockchain-explorer/")
        print(f"\n💡 NEXT STEPS:")
        print(f"   1. Start Django: python manage.py runserver")
        print(f"   2. Create energy trades")
        print(f"   3. Watch transactions in Ganache!")
    else:
        print(f"\n❌ SETUP FAILED - Please check errors above")
    
    print("="*60)

if __name__ == "__main__":
    main()




