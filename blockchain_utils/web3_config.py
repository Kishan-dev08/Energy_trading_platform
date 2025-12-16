"""
Web3 configuration and connection utilities
"""
from web3 import Web3
from django.conf import settings
import json
import os

class Web3Config:
    def __init__(self):
        self.w3 = None
        self.contract = None
        self.account = None
        self.private_key = None
        
    def connect_to_ganache(self, ganache_url=None):
        """Connect to Ganache local blockchain"""
        if ganache_url is None:
            ganache_url = getattr(settings, 'GANACHE_URL', 'http://127.0.0.1:7545')
        
        try:
            self.w3 = Web3(Web3.HTTPProvider(ganache_url))
            
            if self.w3.is_connected():
                print(f"✅ Connected to Ganache at {ganache_url}")
                print(f"📊 Block number: {self.w3.eth.block_number}")
                print(f"💰 Available accounts: {len(self.w3.eth.accounts)}")
                return True
            else:
                print(f"❌ Failed to connect to Ganache at {ganache_url}")
                return False
                
        except Exception as e:
            print(f"❌ Error connecting to Ganache: {str(e)}")
            return False
    
    def get_accounts(self):
        """Get available accounts from Ganache"""
        if self.w3 and self.w3.is_connected():
            return self.w3.eth.accounts
        return []
    
    def get_account_balance(self, account_address):
        """Get ETH balance of an account"""
        if self.w3 and self.w3.is_connected():
            balance_wei = self.w3.eth.get_balance(account_address)
            balance_eth = self.w3.from_wei(balance_wei, 'ether')
            return float(balance_eth)
        return 0
    
    def set_default_account(self, account_address, private_key=None):
        """Set default account for transactions"""
        self.account = account_address
        self.private_key = private_key
        if self.w3:
            self.w3.eth.default_account = account_address
    
    def load_contract(self, contract_address=None, abi_file_path=None):
        """Load the EnergyTrading smart contract"""
        if not self.w3 or not self.w3.is_connected():
            print("❌ Not connected to blockchain")
            return False
        
        try:
            # Use contract address from settings if not provided
            if contract_address is None:
                contract_address = getattr(settings, 'CONTRACT_ADDRESS', '')
            
            if not contract_address:
                print("❌ No contract address provided")
                return False
            
            # Load ABI from file or use default
            if abi_file_path and os.path.exists(abi_file_path):
                with open(abi_file_path, 'r') as f:
                    contract_abi = json.load(f)
            else:
                # Default ABI for our EnergyTrading contract
                contract_abi = self.get_default_contract_abi()
            
            # Create contract instance
            self.contract = self.w3.eth.contract(
                address=self.w3.to_checksum_address(contract_address),
                abi=contract_abi
            )
            
            print(f"✅ Contract loaded at {contract_address}")
            return True
            
        except Exception as e:
            print(f"❌ Error loading contract: {str(e)}")
            return False
    
    def get_default_contract_abi(self):
        """Default ABI for EnergyTrading contract"""
        # This will be populated after we compile the contract
        return []
    
    def send_transaction(self, function_call, value=0):
        """Send a transaction to the smart contract"""
        if not self.contract or not self.account:
            print("❌ Contract or account not set")
            return None
        
        try:
            # Build transaction
            transaction = function_call.build_transaction({
                'from': self.account,
                'value': value,
                'gas': 3000000,
                'gasPrice': self.w3.to_wei('20', 'gwei'),
                'nonce': self.w3.eth.get_transaction_count(self.account),
            })
            
            # Sign transaction if private key is available
            if self.private_key:
                signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)
                tx_hash = self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)
            else:
                # For Ganache, we can send without signing if account is unlocked
                tx_hash = self.w3.eth.send_transaction(transaction)
            
            # Wait for transaction receipt
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if tx_receipt.status == 1:
                print(f"✅ Transaction successful: {tx_hash.hex()}")
                return tx_receipt
            else:
                print(f"❌ Transaction failed: {tx_hash.hex()}")
                return None
                
        except Exception as e:
            print(f"❌ Error sending transaction: {str(e)}")
            return None
    
    def call_contract_function(self, function_name, *args):
        """Call a read-only contract function"""
        if not self.contract:
            print("❌ Contract not loaded")
            return None
        
        try:
            function = getattr(self.contract.functions, function_name)
            result = function(*args).call()
            return result
        except Exception as e:
            print(f"❌ Error calling function {function_name}: {str(e)}")
            return None

# Global Web3 instance
web3_config = Web3Config()

def get_web3_instance():
    """Get the global Web3 instance"""
    return web3_config




