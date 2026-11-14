from datetime import timedelta
from django.utils import timezone

MaxLoginAttempt = 3
LockOutDuration = timedelta(minutes=5)

def is_account_locked(user):
    
    if not user.locked_until:
        return False
    
    if timezone.now() < user.locked_until:
        return False
    
    reset_login_attempts(user)
        
    return False

def record_failed_login(user):
    user.failed_login_attempt += 1
    
    if user.failed_login_attempt >= MaxLoginAttempt:
        user.locked_until = (timezone.now()+LockOutDuration)
    user.save(
        update_fields=[
            "failed_login_attempt",
            "locked_until",
        ]
    )

def reset_login_attempts(user):
    user.failed_login_attempt = 0
    user.locked_until = None

    user.save(
        update_fields=[
            "failed_login_attempt",
            "locked_until",
        ]
    )