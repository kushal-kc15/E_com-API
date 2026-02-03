from rest_framework.throttling import UserRateThrottle, AnonRateThrottle, SimpleRateThrottle

class AnonBurstRateThrottle(AnonRateThrottle):
    scope = 'anon_burst'

class AnonSustainedRateThrottle(AnonRateThrottle):
    scope = 'anon_sustained'

class UserBurstRateThrottle(UserRateThrottle):
    scope = 'user_burst'

class UserSustainedRateThrottle(UserRateThrottle):
    scope = 'user_sustained'

class LoginRateThrottle(AnonRateThrottle):
    scope = 'login'

class RegistrationRateThrottle(AnonRateThrottle):
    scope = 'registration'

class ReviewRateThrottle(UserRateThrottle):
    scope = 'review'

class OrderRateThrottle(UserRateThrottle):
    scope = 'order'

class CartActionThrottle(UserRateThrottle):
    scope = 'cart_action'

class SearchRateThrottle(SimpleRateThrottle):
    scope = 'search'

    def get_cache_key(self, request, view):
        if request.user and request.user.is_authenticated:
            ident = request.user.pk
        else:
            ident = self.get_ident(request)
        return self.cache_format % {'scope': self.scope, 'ident': ident}

class PremiumUserThrottle(UserRateThrottle):
    scope = 'premium'

    def allow_request(self, request, view):
        if request.user and request.user.is_authenticated:
            if request.user.is_staff:
                self.scope = 'premium'
            else:
                self.scope = 'user_burst'
        return super().allow_request(request, view)