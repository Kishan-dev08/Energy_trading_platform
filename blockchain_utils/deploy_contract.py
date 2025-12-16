"""
Deploy EnergyTrading smart contract to Ganache
"""
import json
import os
from solcx import compile_source, install_solc, set_solc_version
from web3 import Web3
from .web3_config import get_web3_instance

def compile_contract(contract_path):
    """Compile the Solidity contract"""
    try:
        # Install and set Solidity compiler version
        install_solc('0.8.19')
        set_solc_version('0.8.19')
        
        # Read contract source code
        with open(contract_path, 'r') as file:
            contract_source = file.read()
        
        # Compile contract
        compiled_sol = compile_source(contract_source)
        contract_interface = compiled_sol['<stdin>:EnergyTrading']
        
        print("✅ Contract compiled successfully")
        return contract_interface
        
    except Exception as e:
        print(f"❌ Error compiling contract: {str(e)}")
        return None

def deploy_contract(w3_instance, contract_interface, deployer_account):
    """Deploy the compiled contract to blockchain"""
    try:
        # Create contract factory
        contract = w3_instance.w3.eth.contract(
            abi=contract_interface['abi'],
            bytecode=contract_interface['bytecode']
        )
        
        # Build deployment transaction
        construct_txn = contract.constructor().build_transaction({
            'from': deployer_account,
            'gas': 3000000,
            'gasPrice': w3_instance.w3.to_wei('20', 'gwei'),
            'nonce': w3_instance.w3.eth.get_transaction_count(deployer_account),
        })
        
        # Send transaction
        tx_hash = w3_instance.w3.eth.send_transaction(construct_txn)
        
        # Wait for transaction receipt
        tx_receipt = w3_instance.w3.eth.wait_for_transaction_receipt(tx_hash)
        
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

def save_deployment_info(contract_address, abi, deployment_file='deployment.json'):
    """Save deployment information to file"""
    try:
        deployment_info = {
            'contract_address': contract_address,
            'abi': abi,
            'deployment_block': None  # Could be added later
        }
        
        # Save to blockchain_utils directory
        deployment_path = os.path.join(os.path.dirname(__file__), deployment_file)
        
        with open(deployment_path, 'w') as f:
            json.dump(deployment_info, f, indent=2)
        
        print(f"✅ Deployment info saved to {deployment_path}")
        return True
        
    except Exception as e:
        print(f"❌ Error saving deployment info: {str(e)}")
        return False

def main():
    """Main deployment function"""
    print("🚀 Starting smart contract deployment...")
    
    # Connect to Ganache
    w3_instance = get_web3_instance()
    if not w3_instance.connect_to_ganache():
        print("❌ Failed to connect to Ganache. Make sure Ganache is running on port 7545")
        return False
    
    # Get deployer account
    accounts = w3_instance.get_accounts()
    if not accounts:
        print("❌ No accounts available")
        return False
    
    deployer_account = accounts[0]
    print(f"🔑 Using deployer account: {deployer_account}")
    print(f"💰 Account balance: {w3_instance.get_account_balance(deployer_account)} ETH")
    
    # Set default account
    w3_instance.set_default_account(deployer_account)
    
    # Contract path
    contract_path = os.path.join(os.path.dirname(__file__), '..', 'contracts', 'EnergyTrading.sol')
    
    # Compile contract
    contract_interface = compile_contract(contract_path)
    if not contract_interface:
        return False
    
    # Deploy contract
    contract_address, abi = deploy_contract(w3_instance, contract_interface, deployer_account)
    if not contract_address:
        return False
    
    # Save deployment info
    save_deployment_info(contract_address, abi)
    
    # Load the deployed contract
    w3_instance.load_contract(contract_address)
    
    print("\n🎉 Deployment completed successfully!")
    print(f"📄 Contract Address: {contract_address}")
    print(f"🔧 You can now update your Django settings with this contract address")
    
    return True

if __name__ == "__main__":
    main()




