from rest_framework.throttling import AnonRateThrottle

class LoginThrottling(AnonRateThrottle):
    scope = "login"