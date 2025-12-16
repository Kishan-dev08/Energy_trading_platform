from django.urls import path
from . import views

urlpatterns = [
    # Public pages
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('market/', views.market, name='market'),
    path('trade/<int:trade_id>/', views.trade_detail, name='trade_detail'),
    
    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # User dashboard and profile
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    path('trade-history/', views.trade_history, name='trade_history'),
    
    # Trading
    path('create-trade/', views.create_trade, name='create_trade'),
    path('sell-my-energy/', views.sell_my_energy, name='sell_my_energy'),
    path('buy-energy/<int:trade_id>/', views.buy_energy, name='buy_energy'),
    path('complete-trade/<int:trade_id>/', views.complete_trade, name='complete_trade'),
    
    # Debug
    path('test-auth/', views.test_auth, name='test_auth'),
    path('debug-auth/', views.debug_auth, name='debug_auth'),
    
    # Blockchain
    path('blockchain-explorer/', views.blockchain_explorer, name='blockchain_explorer'),
]
