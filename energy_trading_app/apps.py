from django.apps import AppConfig


class EnergyTradingAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'energy_trading_app'
    
    def ready(self):
        import energy_trading_app.signals