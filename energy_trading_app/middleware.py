from django.shortcuts import redirect
from django.urls import reverse
from django.contrib.auth import logout
from django.contrib import messages

class AdminRedirectMiddleware:
    """
    Middleware to handle admin redirects and user session validation
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Check if logged-in user still exists in database
        if request.user.is_authenticated:
            try:
                # Try to access user data to verify user still exists
                request.user.refresh_from_db()
                if not request.user.pk:  # User was deleted
                    logout(request)
                    messages.warning(request, 'Your account has been removed. Please contact administrator.')
                    return redirect('home')
            except:
                # User no longer exists, clear session
                logout(request)
                messages.warning(request, 'Session expired. Please login again.')
                return redirect('home')
        
        response = self.get_response(request)
        return response
