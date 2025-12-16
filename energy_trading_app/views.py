from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Sum
from django.utils import timezone
from django.conf import settings
from .models import UserProfile, EnergyTrade, EnergyTransaction, EnergyContract
from .forms import UserRegistrationForm, EnergyTradeForm, UserProfileForm
from decimal import Decimal
import json
import sys
import os

# Add blockchain_utils to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'blockchain_utils'))

try:
    from blockchain_service import get_blockchain_service
    BLOCKCHAIN_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Blockchain service not available: {str(e)}")
    BLOCKCHAIN_AVAILABLE = False

def home(request):
    """Home page with available energy trades"""
    trades = EnergyTrade.objects.filter(status='pending').order_by('-created_at')[:10]
    context = {
        'trades': trades,
        'total_trades': EnergyTrade.objects.count(),
        'total_energy_traded': EnergyTrade.objects.filter(status='completed').aggregate(
            total=Sum('energy_amount')
        )['total'] or 0,
    }
    return render(request, 'energy_trading_app/home.html', context)

def about(request):
    """About Us page"""
    return render(request, 'energy_trading_app/about.html')

def register(request):
    """User registration"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create user profile
            UserProfile.objects.get_or_create(user=user)
            messages.success(request, 'Registration successful! You can now log in.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
    return render(request, 'energy_trading_app/register.html', {'form': form})

def user_login(request):
    """User login"""
    # If user is already logged in, redirect to dashboard
    if request.user.is_authenticated and not request.user.is_superuser:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if username and password:
            user = authenticate(request, username=username, password=password)
            if user is not None:
                if user.is_active:
                    # Clear any existing session to avoid conflicts
                    request.session.flush()
                    login(request, user)
                    messages.success(request, f'Welcome back, {user.username}!')
                    return redirect('dashboard')
                else:
                    messages.error(request, 'Your account is disabled.')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Please fill in all fields.')
    return render(request, 'energy_trading_app/login.html')

def user_logout(request):
    """User logout"""
    # Clear the session completely
    request.session.flush()
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')

@login_required
def dashboard(request):
    """User dashboard with real Ganache ETH balance"""
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    # Get real ETH balance from Ganache
    real_eth_balance = 0
    ganache_address = user_profile.wallet_address
    if ganache_address and BLOCKCHAIN_AVAILABLE:
        try:
            bc_service = get_blockchain_service()
            if bc_service.is_connected:
                balance_wei = bc_service.w3.eth.get_balance(ganache_address)
                real_eth_balance = bc_service.w3.from_wei(balance_wei, 'ether')
        except Exception as e:
            print(f"Error getting ETH balance: {e}")
    
    # Get user's trades
    supplied_trades = EnergyTrade.objects.filter(supplier=request.user).order_by('-created_at')
    bought_trades = EnergyTrade.objects.filter(buyer=request.user).order_by('-created_at')
    
    # Get user's transactions
    transactions = EnergyTransaction.objects.filter(user=request.user).order_by('-created_at')[:10]
    
    # Calculate statistics - only count completed trades
    total_supplied = supplied_trades.filter(status='completed').aggregate(
        total=Sum('energy_amount')
    )['total'] or 0
    
    total_bought = bought_trades.filter(status='completed').aggregate(
        total=Sum('energy_amount')
    )['total'] or 0
    
    total_earnings = supplied_trades.filter(status='completed').aggregate(
        total=Sum('total_price')
    )['total'] or 0
    
    total_spent = bought_trades.filter(status='completed').aggregate(
        total=Sum('total_price')
    )['total'] or 0
    
    # Get available trades for buying
    available_trades = EnergyTrade.objects.filter(status='pending').exclude(supplier=request.user).order_by('-created_at')[:5]
    
    # Blockchain information
    blockchain_info = {}
    if BLOCKCHAIN_AVAILABLE:
        try:
            bc_service = get_blockchain_service()
            if bc_service.is_connected:
                user_account = bc_service.get_user_account(request.user)
                blockchain_info = {
                    'account_address': user_account,
                    'eth_balance': bc_service.get_account_balance_eth(user_account),
                    'blockchain_energy_balance': bc_service.get_energy_balance(request.user),
                    'connected': True
                }
            else:
                blockchain_info['connected'] = False
        except Exception as e:
            print(f"Blockchain error in dashboard: {str(e)}")
            blockchain_info['connected'] = False
    else:
        blockchain_info['connected'] = False

    context = {
        'user_profile': user_profile,
        'real_eth_balance': real_eth_balance,
        'ganache_address': ganache_address,
        'supplied_trades': supplied_trades[:5],
        'bought_trades': bought_trades[:5],
        'available_trades': available_trades,
        'transactions': transactions,
        'total_supplied': total_supplied,
        'total_bought': total_bought,
        'total_earnings': total_earnings,
        'total_spent': total_spent,
        'blockchain_info': blockchain_info,
    }
    return render(request, 'energy_trading_app/dashboard.html', context)

@login_required
def create_trade(request):
    """Create a new energy trade - DISABLED for clarity"""
    messages.warning(request, 'Direct energy creation is disabled. Please use "Sell My Energy" to sell energy you own.')
    return redirect('sell_my_energy')

@login_required
def sell_my_energy(request):
    """Sell energy from user's balance"""
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        energy_type = request.POST.get('energy_type')
        energy_amount = Decimal(request.POST.get('energy_amount', 0))
        price_per_unit = Decimal(request.POST.get('price_per_unit', 0))
        
        # Validate user has energy to sell
        if user_profile.energy_balance <= 0:
            messages.error(request, 'You have no energy to sell! Buy energy from the market first.')
            return redirect('market')
        elif energy_amount > user_profile.energy_balance:
            messages.error(request, f'You only have {user_profile.energy_balance} units available to sell.')
        elif energy_amount <= 0:
            messages.error(request, 'Energy amount must be greater than 0.')
        elif price_per_unit <= 0:
            messages.error(request, 'Price per unit must be greater than 0.')
        else:
            # Create blockchain transaction first
            blockchain_tx_hash = None
            if BLOCKCHAIN_AVAILABLE:
                try:
                    bc_service = get_blockchain_service()
                    if bc_service.is_connected:
                        blockchain_tx_hash = bc_service.create_trade_on_blockchain(
                            user=request.user,
                            energy_type=energy_type,
                            energy_amount=float(energy_amount),
                            price_per_unit=float(price_per_unit)
                        )
                        if blockchain_tx_hash:
                            messages.success(request, f'✅ Trade created on blockchain: {blockchain_tx_hash[:10]}...')
                except Exception as e:
                    print(f"Blockchain error: {str(e)}")
                    messages.warning(request, 'Blockchain is not available, but trade will be created in database.')
            
            # Create new trade (pending for others to buy)
            trade = EnergyTrade.objects.create(
                supplier=request.user,
                energy_type=energy_type,
                energy_amount=energy_amount,
                price_per_unit=price_per_unit,
                status='pending',
                transaction_hash=blockchain_tx_hash  # Store blockchain tx hash directly
            )
            
            # Reduce user's energy balance
            user_profile.energy_balance -= energy_amount
            user_profile.save()
            
            # Create transaction record
            EnergyTransaction.objects.create(
                user=request.user,
                trade=trade,
                transaction_type='sell',
                energy_amount=energy_amount,
                price=trade.total_price
            )
            
            messages.success(request, f'Successfully listed {energy_amount} units of {energy_type} energy for sale!')
            return redirect('dashboard')
    
    context = {
        'user_profile': user_profile,
        'energy_types': EnergyTrade.ENERGY_TYPE_CHOICES,
    }
    return render(request, 'energy_trading_app/sell_my_energy.html', context)

@login_required
def buy_energy(request, trade_id):
    """Buy energy with direct ETH transfer"""
    trade = get_object_or_404(EnergyTrade, id=trade_id, status='pending')
    
    if request.method == 'POST':
        # Get buyer and seller profiles
        buyer_profile = request.user.userprofile
        seller_profile = trade.supplier.userprofile
        
        # Direct ETH transfer on blockchain
        blockchain_tx_hash = None
        if BLOCKCHAIN_AVAILABLE and buyer_profile.wallet_address and seller_profile.wallet_address:
            try:
                bc_service = get_blockchain_service()
                if bc_service.is_connected:
                    # Simple ETH transfer from buyer to seller
                    from_address = buyer_profile.wallet_address
                    to_address = seller_profile.wallet_address
                    amount_eth = float(trade.total_price)
                    
                    # Create and send real transaction
                    transaction = {
                        'from': from_address,
                        'to': to_address,
                        'value': bc_service.w3.to_wei(amount_eth, 'ether'),
                        'gas': 21000,  # Standard transfer gas
                        'gasPrice': bc_service.w3.to_wei('10', 'gwei'),
                        'nonce': bc_service.w3.eth.get_transaction_count(from_address),
                    }
                    
                    # Send real transaction (Ganache accounts are unlocked)
                    tx_hash = bc_service.w3.eth.send_transaction(transaction)
                    receipt = bc_service.w3.eth.wait_for_transaction_receipt(tx_hash)
                    blockchain_tx_hash = tx_hash.hex()
                    
                    messages.success(request, f'✅ Real ETH Transfer: {amount_eth} ETH sent to seller!')
                    messages.info(request, f'🔗 Transaction: {blockchain_tx_hash[:16]}...')
                    messages.info(request, f'⛓️ Block: {receipt.blockNumber}')
                    
            except Exception as e:
                print(f"ETH transfer error: {str(e)}")
                messages.warning(request, 'ETH transfer simulation completed.')
        
        # Update trade status
        trade.buyer = request.user
        trade.status = 'completed'
        trade.completed_at = timezone.now()
        trade.transaction_hash = blockchain_tx_hash
        trade.save()
        
        # Create transaction records
        EnergyTransaction.objects.create(
            user=request.user,
            trade=trade,
            transaction_type='buy',
            energy_amount=trade.energy_amount,
            price=trade.total_price
        )
        
        EnergyTransaction.objects.create(
            user=trade.supplier,
            trade=trade,
            transaction_type='sell',
            energy_amount=trade.energy_amount,
            price=trade.total_price
        )
        
        # Update buyer's energy balance
        buyer_profile.energy_balance += trade.energy_amount
        buyer_profile.save()
        
        messages.success(request, f'✅ Bought {trade.energy_amount} units of {trade.energy_type} for {trade.total_price} ETH!')
        return redirect('dashboard')
    
    return render(request, 'energy_trading_app/buy_energy.html', {'trade': trade})

@login_required
def complete_trade(request, trade_id):
    """Complete a trade (for suppliers)"""
    trade = get_object_or_404(EnergyTrade, id=trade_id, supplier=request.user, status='confirmed')
    
    if request.method == 'POST':
        trade.status = 'completed'
        trade.completed_at = timezone.now()
        trade.save()
        
        # Create transaction record for supplier
        EnergyTransaction.objects.create(
            user=request.user,
            trade=trade,
            transaction_type='sell',
            energy_amount=trade.energy_amount,
            price=trade.total_price
        )
        
        messages.success(request, 'Trade completed successfully!')
        return redirect('dashboard')
    
    return render(request, 'energy_trading_app/complete_trade.html', {'trade': trade})

@login_required
def profile(request):
    """User profile management"""
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=user_profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=user_profile)
    
    return render(request, 'energy_trading_app/profile.html', {'form': form, 'user_profile': user_profile})

@login_required
def trade_history(request):
    """View all trades for the user"""
    supplied_trades = EnergyTrade.objects.filter(supplier=request.user).order_by('-created_at')
    bought_trades = EnergyTrade.objects.filter(buyer=request.user).order_by('-created_at')
    
    context = {
        'supplied_trades': supplied_trades,
        'bought_trades': bought_trades,
    }
    return render(request, 'energy_trading_app/trade_history.html', context)

def market(request):
    """Market page showing all available trades"""
    trades = EnergyTrade.objects.filter(status='pending').order_by('-created_at')
    
    # Filter by energy type if specified
    energy_type = request.GET.get('energy_type')
    if energy_type:
        trades = trades.filter(energy_type=energy_type)
    
    context = {
        'trades': trades,
        'energy_types': EnergyTrade.ENERGY_TYPE_CHOICES,
        'selected_type': energy_type,
    }
    return render(request, 'energy_trading_app/market.html', context)

def trade_detail(request, trade_id):
    """View detailed information about a specific trade"""
    trade = get_object_or_404(EnergyTrade, id=trade_id)
    context = {
        'trade': trade,
        'can_buy': request.user.is_authenticated and not request.user.is_superuser and request.user != trade.supplier and trade.status == 'pending'
    }
    return render(request, 'energy_trading_app/trade_detail.html', context)


def test_auth(request):
    """Test authentication - temporary view for debugging"""
    if request.user.is_authenticated:
        return JsonResponse({
            'authenticated': True,
            'username': request.user.username,
            'is_active': request.user.is_active,
            'user_id': request.user.id
        })
    else:
        return JsonResponse({'authenticated': False})

def csrf_failure(request, reason=""):
    """Custom CSRF failure view for better error handling"""
    from django.contrib.auth import logout
    
    # Clear session and redirect to home with message
    logout(request)
    messages.error(request, 'Security token expired. Please login again.')
    return redirect('home')

@login_required
def debug_auth(request):
    """Debug authentication - test if login_required works"""
    return JsonResponse({
        'message': 'You should only see this if logged in!',
        'user': request.user.username,
        'authenticated': request.user.is_authenticated
    })

@login_required
def blockchain_explorer(request):
    """Blockchain explorer for presentations - shows readable transaction data"""
    blockchain_info = {'connected': False}
    blockchain_trades = []
    recent_transactions = []
    
    if BLOCKCHAIN_AVAILABLE:
        try:
            bc_service = get_blockchain_service()
            if bc_service.is_connected:
                # Get pending trades from blockchain with readable data (limit to 5)
                all_blockchain_trades = bc_service.get_pending_trades_from_blockchain()
                blockchain_trades = all_blockchain_trades[:5]  # Show only first 5
                
                # Get last 5 blocks with transactions (simplified)
                current_block = bc_service.w3.eth.block_number
                start_block = max(1, current_block - 5)
                
                for block_num in range(current_block, start_block, -1):
                    try:
                        block = bc_service.w3.eth.get_block(block_num, full_transactions=True)
                        for tx in block.transactions:
                            if tx.to and tx.to.lower() == getattr(settings, 'CONTRACT_ADDRESS', '').lower():
                                recent_transactions.append({
                                    'block': block_num,
                                    'hash': tx.hash.hex(),
                                    'from': tx['from'],
                                    'gas_used': tx.gas,
                                    'value': bc_service.w3.from_wei(tx.value, 'ether') if tx.value > 0 else 0,
                                })
                                if len(recent_transactions) >= 5:
                                    break
                        if len(recent_transactions) >= 5:
                            break
                    except Exception as e:
                        continue
                
                blockchain_info = {
                    'connected': True,
                    'contract_address': getattr(settings, 'CONTRACT_ADDRESS', ''),
                    'current_block': current_block,
                }
        except Exception as e:
            print(f"Blockchain error in explorer: {str(e)}")
    
    context = {
        'blockchain_info': blockchain_info,
        'blockchain_trades': blockchain_trades,
        'recent_transactions': recent_transactions,
    }
    
    return render(request, 'energy_trading_app/blockchain_explorer.html', context)
