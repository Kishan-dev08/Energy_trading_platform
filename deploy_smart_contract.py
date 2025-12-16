#!/usr/bin/env python
"""
Standalone script to deploy EnergyTrading smart contract to Ganache
"""
import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'energy_trading.settings')
django.setup()

# Now import our blockchain utilities
sys.path.append(os.path.join(os.path.dirname(__file__), 'blockchain_utils'))

import json
from solcx import compile_source, install_solc, set_solc_version
from web3 import Web3
from django.conf import settings

def compile_contract():
    """Compile the Solidity contract"""
    try:
        print("🔧 Installing Solidity compiler...")
        install_solc('0.8.19')
        set_solc_version('0.8.19')
        
        # Read contract source code
        contract_path = os.path.join(os.path.dirname(__file__), 'contracts', 'EnergyTrading.sol')
        with open(contract_path, 'r') as file:
            contract_source = file.read()
        
        print("🔨 Compiling contract...")
        compiled_sol = compile_source(
            contract_source,
            output_values=['abi', 'bin']
        )
        
        # Get the contract interface
        contract_name = '<stdin>:EnergyTrading'
        contract_interface = {
            'abi': compiled_sol[contract_name]['abi'],
            'bytecode': compiled_sol[contract_name]['bin']
        }
        
        print("✅ Contract compiled successfully")
        return contract_interface
        
    except Exception as e:
        print(f"❌ Error compiling contract: {str(e)}")
        return None

def connect_to_ganache():
    """Connect to Ganache"""
    try:
        ganache_url = 'http://127.0.0.1:7545'
        w3 = Web3(Web3.HTTPProvider(ganache_url))
        
        if w3.is_connected():
            print(f"✅ Connected to Ganache at {ganache_url}")
            print(f"📊 Block number: {w3.eth.block_number}")
            print(f"💰 Available accounts: {len(w3.eth.accounts)}")
            return w3
        else:
            print(f"❌ Failed to connect to Ganache")
            print("🔍 Make sure Ganache GUI is running on port 7545")
            return None
            
    except Exception as e:
        print(f"❌ Error connecting to Ganache: {str(e)}")
        print("🔍 Make sure Ganache GUI is running on port 7545")
        return None

def deploy_contract(w3, contract_interface):
    """Deploy the compiled contract"""
    try:
        # Get accounts
        accounts = w3.eth.accounts
        if not accounts:
            print("❌ No accounts available")
            return None, None
        
        deployer_account = accounts[0]
        print(f"🔑 Using deployer account: {deployer_account}")
        
        # Get balance
        balance_wei = w3.eth.get_balance(deployer_account)
        balance_eth = w3.from_wei(balance_wei, 'ether')
        print(f"💰 Account balance: {balance_eth} ETH")
        
        # Create contract factory
        contract = w3.eth.contract(
            abi=contract_interface['abi'],
            bytecode=contract_interface['bytecode']
        )
        
        print("🚀 Deploying contract...")
        
        # Deploy contract
        tx_hash = contract.constructor().transact({'from': deployer_account})
        
        # Wait for transaction receipt
        tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        
        if tx_receipt.status == 1:
            contract_address = tx_receipt.contractAddress
            print(f"✅ Contract deployed successfully!")
            print(f"📄 Contract address: {contract_address}")
            print(f"⛽ Gas used: {tx_receipt.gasUsed}")
            return contract_address, contract_interface['abi']
        else:
            print("❌ Contract deployment failed")
            return None, None
            
    except Exception as e:
        print(f"❌ Error deploying contract: {str(e)}")
        return None, None

def save_deployment_info(contract_address, abi):
    """Save deployment information"""
    try:
        deployment_info = {
            'contract_address': contract_address,
            'abi': abi
        }
        
        # Save to blockchain_utils directory
        deployment_file = os.path.join(os.path.dirname(__file__), 'blockchain_utils', 'deployment.json')
        
        with open(deployment_file, 'w') as f:
            json.dump(deployment_info, f, indent=2)
        
        print(f"✅ Deployment info saved to {deployment_file}")
        
        # Also print the contract address for settings.py
        print("\n" + "="*60)
        print("📋 COPY THIS CONTRACT ADDRESS TO YOUR SETTINGS:")
        print("="*60)
        print(f"CONTRACT_ADDRESS = '{contract_address}'")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving deployment info: {str(e)}")
        return False

def main():
    """Main deployment function"""
    print("🚀 Starting smart contract deployment to Ganache...")
    print("="*60)
    
    # Connect to Ganache
    w3 = connect_to_ganache()
    if not w3:
        return False
    
    # Compile contract
    contract_interface = compile_contract()
    if not contract_interface:
        return False
    
    # Deploy contract
    contract_address, abi = deploy_contract(w3, contract_interface)
    if not contract_address:
        return False
    
    # Save deployment info
    save_deployment_info(contract_address, abi)
    
    print("\n🎉 Deployment completed successfully!")
    print("🔧 Next step: Update CONTRACT_ADDRESS in settings.py")
    
    return True

if __name__ == "__main__":
    main()
