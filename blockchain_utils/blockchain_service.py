"""
Blockchain service for Django integration
Handles all blockchain interactions for the energy trading platform
"""
import json
import os
from web3 import Web3
from django.conf import settings
from django.contrib.auth.models import User

class BlockchainService:
    def __init__(self):
        self.w3 = None
        self.contract = None
        self.is_connected = False
        self.deployment_info = None
        self.user_accounts = {}  # Map Django users to blockchain accounts
        
    def connect(self):
        """Connect to Ganache and load contract"""
        try:
            # Connect to Ganache
            ganache_url = getattr(settings, 'GANACHE_URL', 'http://127.0.0.1:7545')
            self.w3 = Web3(Web3.HTTPProvider(ganache_url))
            
            if not self.w3.is_connected():
                print(f"❌ Failed to connect to Ganache at {ganache_url}")
                return False
            
            # Load contract
            contract_address = getattr(settings, 'CONTRACT_ADDRESS', '')
            if not contract_address:
                print("❌ No contract address in settings")
                return False
            
            # Load deployment info
            deployment_file = os.path.join(os.path.dirname(__file__), 'deployment.json')
            if not os.path.exists(deployment_file):
                print(f"❌ Deployment file not found: {deployment_file}")
                return False
            
            with open(deployment_file, 'r') as f:
                self.deployment_info = json.load(f)
            
            # Create contract instance
            self.contract = self.w3.eth.contract(
                address=self.w3.to_checksum_address(contract_address),
                abi=self.deployment_info['abi']
            )
            
            self.is_connected = True
            print(f"✅ Connected to blockchain and loaded contract")
            return True
            
        except Exception as e:
            print(f"❌ Error connecting to blockchain: {str(e)}")
            return False
    
    def get_user_account(self, user):
        """Get or assign a blockchain account for a Django user"""
        if not self.is_connected:
            return None
        
        user_id = str(user.id)
        
        # Check if user already has an account assigned
        if user_id in self.user_accounts:
            return self.user_accounts[user_id]
        
        # Get available accounts from Ganache
        accounts = self.w3.eth.accounts
        if not accounts:
            return None
        
        # Assign an account based on user ID (simple mapping)
        # Account 0 is reserved for contract deployment
        # Accounts 1-9 are available for users
        account_index = (user.id % 9) + 1
        if account_index < len(accounts):
            assigned_account = accounts[account_index]
            self.user_accounts[user_id] = assigned_account
            return assigned_account
        
        return None
    
    def get_account_balance_eth(self, account_address):
        """Get ETH balance of an account"""
        if not self.is_connected or not account_address:
            return 0
        
        try:
            balance_wei = self.w3.eth.get_balance(account_address)
            balance_eth = self.w3.from_wei(balance_wei, 'ether')
            return float(balance_eth)
        except:
            return 0
    
    def get_energy_balance(self, user):
        """Get energy balance from blockchain for a user"""
        if not self.is_connected:
            return 0
        
        account = self.get_user_account(user)
        if not account:
            return 0
        
        try:
            balance = self.contract.functions.getEnergyBalance(account).call()
            return balance / 100  # Convert from scaled units
        except Exception as e:
            print(f"Error getting energy balance: {str(e)}")
            return 0
    
    def create_trade_on_blockchain(self, user, energy_type, energy_amount, price_per_unit):
        """Create a new trade on the blockchain"""
        if not self.is_connected:
            return None
        
        account = self.get_user_account(user)
        if not account:
            return None
        
        try:
            # Convert amounts to blockchain units (scaled by 100 for decimals)
            energy_amount_scaled = int(energy_amount * 100)
            price_per_unit_wei = self.w3.to_wei(price_per_unit, 'ether')
            
            # Call contract function
            tx_hash = self.contract.functions.createTrade(
                energy_type,
                energy_amount_scaled,
                price_per_unit_wei
            ).transact({'from': account})
            
            # Wait for transaction receipt
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if tx_receipt.status == 1:
                print(f"✅ Trade created on blockchain: {tx_hash.hex()}")
                return tx_hash.hex()
            else:
                print(f"❌ Transaction failed: {tx_hash.hex()}")
                return None
                
        except Exception as e:
            print(f"❌ Error creating trade on blockchain: {str(e)}")
            return None
    
    def buy_energy_on_blockchain(self, user, trade_id, total_price):
        """Buy energy from the blockchain"""
        if not self.is_connected:
            return None
        
        account = self.get_user_account(user)
        if not account:
            return None
        
        try:
            # Convert price to wei
            total_price_wei = self.w3.to_wei(total_price, 'ether')
            
            # Call contract function
            tx_hash = self.contract.functions.buyEnergy(trade_id).transact({
                'from': account,
                'value': total_price_wei
            })
            
            # Wait for transaction receipt
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if tx_receipt.status == 1:
                print(f"✅ Energy bought on blockchain: {tx_hash.hex()}")
                return tx_hash.hex()
            else:
                print(f"❌ Transaction failed: {tx_hash.hex()}")
                return None
                
        except Exception as e:
            print(f"❌ Error buying energy on blockchain: {str(e)}")
            return None
    
    def get_pending_trades_from_blockchain(self):
        """Get all pending trades from blockchain"""
        if not self.is_connected:
            return []
        
        try:
            trade_ids = self.contract.functions.getPendingTrades().call()
            trades = []
            
            for trade_id in trade_ids:
                trade_data = self.contract.functions.getTrade(trade_id).call()
                
                # Convert blockchain data to readable format
                trade = {
                    'id': trade_data[0],
                    'supplier': trade_data[1],
                    'buyer': trade_data[2],
                    'energy_type': trade_data[3],
                    'energy_amount': trade_data[4] / 100,  # Convert from scaled units
                    'price_per_unit': self.w3.from_wei(trade_data[5], 'ether'),
                    'total_price': self.w3.from_wei(trade_data[6], 'ether'),
                    'status': trade_data[7],
                    'created_at': trade_data[8],
                    'completed_at': trade_data[9]
                }
                trades.append(trade)
            
            return trades
            
        except Exception as e:
            print(f"❌ Error getting pending trades: {str(e)}")
            return []
    
    def add_energy_balance(self, user, amount):
        """Add energy balance to user (for testing/admin purposes)"""
        if not self.is_connected:
            return False
        
        account = self.get_user_account(user)
        if not account:
            return False
        
        try:
            # Get contract owner account (first account)
            owner_account = self.w3.eth.accounts[0]
            
            # Convert amount to scaled units
            amount_scaled = int(amount * 100)
            
            # Call contract function
            tx_hash = self.contract.functions.addEnergyBalance(
                account, 
                amount_scaled
            ).transact({'from': owner_account})
            
            # Wait for transaction receipt
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if tx_receipt.status == 1:
                print(f"✅ Energy balance added: {tx_hash.hex()}")
                return True
            else:
                print(f"❌ Transaction failed: {tx_hash.hex()}")
                return False
                
        except Exception as e:
            print(f"❌ Error adding energy balance: {str(e)}")
            return False
    
    def get_user_trades_from_blockchain(self, user):
        """Get user's trades from blockchain"""
        if not self.is_connected:
            return []
        
        account = self.get_user_account(user)
        if not account:
            return []
        
        try:
            trade_ids = self.contract.functions.getUserTrades(account).call()
            trades = []
            
            for trade_id in trade_ids:
                trade_data = self.contract.functions.getTrade(trade_id).call()
                
                # Convert blockchain data to readable format
                trade = {
                    'id': trade_data[0],
                    'supplier': trade_data[1],
                    'buyer': trade_data[2],
                    'energy_type': trade_data[3],
                    'energy_amount': trade_data[4] / 100,  # Convert from scaled units
                    'price_per_unit': self.w3.from_wei(trade_data[5], 'ether'),
                    'total_price': self.w3.from_wei(trade_data[6], 'ether'),
                    'status': trade_data[7],
                    'created_at': trade_data[8],
                    'completed_at': trade_data[9]
                }
                trades.append(trade)
            
            return trades
            
        except Exception as e:
            print(f"❌ Error getting user trades: {str(e)}")
            return []

# Global blockchain service instance
blockchain_service = BlockchainService()

def get_blockchain_service():
    """Get the global blockchain service instance"""
    if not blockchain_service.is_connected:
        blockchain_service.connect()
    return blockchain_service


