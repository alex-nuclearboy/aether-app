"""Tokens for email verification and password recovery."""

from django.contrib.auth.tokens import PasswordResetTokenGenerator

from accounts.models import User


class EmailVerificationTokenGenerator(PasswordResetTokenGenerator):
    """Bind verification tokens to the account and current email state."""

    key_salt = "accounts.tokens.EmailVerificationTokenGenerator"

    def _make_hash_value(self, user: User, timestamp: int) -> str:
        """Invalidate tokens after email, password, or verification changes."""
        return (
            f"{user.pk}:{user.password}:{timestamp}:"
            f"{user.email}:{user.verified_email}"
        )


email_verification_token = EmailVerificationTokenGenerator()


class AetherPasswordResetTokenGenerator(PasswordResetTokenGenerator):
    """Prevent old reset links returning to validity after an email change."""

    def _make_hash_value(self, user: User, timestamp: int) -> str:
        """Retain the Django hash contract for accounts not yet changed."""
        value = super()._make_hash_value(user, timestamp)
        if user.email_changed_at is not None:
            value += f":{user.email_changed_at.isoformat()}"
        return value


password_reset_token = AetherPasswordResetTokenGenerator()
