from rest_framework.throttling import UserRateThrottle

class CheckoutRateThrottle(UserRateThrottle):
    scope = 'checkout'

class SearchRateThrottle(UserRateThrottle):
    scope = 'search'