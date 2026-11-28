"""User models for the Aether accounts application."""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from accounts.managers import AetherUserManager
from accounts.validators import USERNAME_PATTERN, username_validator


class User(AbstractUser):
    """Aether user account."""

    objects = AetherUserManager()

    username = models.CharField(
        _("username"),
        max_length=32,
        unique=True,
        help_text=_(
            "Required. 3–32 characters. ASCII letters, digits, periods, "
            "underscores, and hyphens only. Must start and end with a "
            "letter or digit."
        ),
        validators=[username_validator],
        error_messages={
            "unique": _("A user with that username already exists."),
        },
    )

    email = models.EmailField(
        _("email address"),
        unique=True,
        error_messages={
            "unique": _("A user with that email address already exists."),
        },
    )

    verified_email = models.EmailField(
        _("verified email"),
        blank=True,
        default="",
        editable=False,
    )

    email_verification_required = models.BooleanField(
        _("email verification required for sign-in"),
        default=False,
        editable=False,
    )

    email_verification_sent_at = models.DateTimeField(
        _("email verification last requested at"),
        null=True,
        blank=True,
        editable=False,
    )

    email_changed_at = models.DateTimeField(
        null=True, blank=True, editable=False,
    )

    @property
    def is_email_verified(self) -> bool:
        """Return whether the current email address is verified."""
        return bool(
            self.verified_email
            and str(self.email).casefold()
            == str(self.verified_email).casefold()
        )

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")

        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    username__regex=USERNAME_PATTERN,
                ),
                name="accounts_user_username_format",
                violation_error_message=_("Enter a valid username."),
            ),
            models.CheckConstraint(
                condition=models.Q(
                    email__regex=r"[^[:space:]]",
                ),
                name="accounts_user_email_not_blank",
                violation_error_message=_(
                    "An email address is required."
                ),
            ),
            models.UniqueConstraint(
                Lower("username"),
                name="accounts_user_username_ci_unique",
                violation_error_message=_(
                    "A user with that username already exists."
                ),
            ),
            models.UniqueConstraint(
                Lower("email"),
                name="accounts_user_email_ci_unique",
                violation_error_message=_(
                    "A user with that email address already exists."
                ),
            ),
        ]


class PasswordResetEmailJob(models.Model):
    """Queue password reset email without storing bearer tokens."""

    class Status(models.TextChoices):
        """Track pending, claimed and terminal delivery states."""

        PENDING = "pending", _("pending")
        PROCESSING = "processing", _("processing")
        SENT = "sent", _("sent")
        CANCELLED = "cancelled", _("cancelled")
        FAILED = "failed", _("failed")

    user = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name="password_reset_email_jobs", editable=False,
    )
    recipient_email = models.EmailField(
        _("recipient email at request time"), editable=False,
    )
    account_signature = models.CharField(
        _("account state signature"), max_length=64, editable=False,
    )
    status = models.CharField(
        _("delivery status"), max_length=12,
        choices=Status.choices, default=Status.PENDING, editable=False,
    )
    attempts = models.PositiveSmallIntegerField(
        _("delivery attempts"), default=0, editable=False,
    )
    available_at = models.DateTimeField(
        _("next delivery attempt"),
        default=timezone.now, editable=False,
    )
    lease_expires_at = models.DateTimeField(
        _("worker lease expiry"), null=True, blank=True, editable=False,
    )
    created_at = models.DateTimeField(
        _("created at"), auto_now_add=True, editable=False,
    )
    sent_at = models.DateTimeField(
        _("sent at"), null=True, blank=True, editable=False,
    )
    last_error_code = models.CharField(
        _("last delivery error category"), max_length=32,
        blank=True, default="", editable=False,
    )

    class Meta:
        verbose_name = _("password reset email delivery")
        verbose_name_plural = _("password reset email deliveries")
        constraints = [
            models.UniqueConstraint(
                fields=["user", "recipient_email"],
                condition=models.Q(status__in=["pending", "processing"]),
                name="accounts_reset_email_active_unique",
            ),
        ]
        indexes = [
            models.Index(
                fields=["status", "available_at"],
                name="accounts_reset_email_due_idx",
            ),
        ]


class PublicRequestCounter(models.Model):
    """Store a privacy-preserving public request count in PostgreSQL."""

    key = models.CharField(
        max_length=64,
        primary_key=True,
        editable=False,
    )
    attempts = models.PositiveIntegerField(default=0, editable=False)
    expires_at = models.DateTimeField(db_index=True, editable=False)

    class Meta:
        verbose_name = _("public request counter")
        verbose_name_plural = _("public request counters")


class VerificationEmailJob(models.Model):
    """Track pending verification delivery without storing email tokens."""

    class Status(models.TextChoices):
        """Distinguish active, delivered and terminal delivery states."""

        PENDING = "pending", _("pending")
        PROCESSING = "processing", _("processing")
        SENT = "sent", _("sent")
        CANCELLED = "cancelled", _("cancelled")
        FAILED = "failed", _("failed")

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="verification_email_jobs",
        editable=False,
    )
    recipient_email = models.EmailField(
        _("recipient email at request time"),
        editable=False,
    )
    status = models.CharField(
        _("delivery status"),
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
        editable=False,
    )
    attempts = models.PositiveSmallIntegerField(
        _("delivery attempts"),
        default=0,
        editable=False,
    )
    available_at = models.DateTimeField(
        _("next delivery attempt"),
        default=timezone.now,
        editable=False,
    )
    lease_expires_at = models.DateTimeField(
        _("worker lease expiry"),
        null=True,
        blank=True,
        editable=False,
    )
    created_at = models.DateTimeField(
        _("created at"),
        auto_now_add=True,
        editable=False,
    )
    sent_at = models.DateTimeField(
        _("sent at"),
        null=True,
        blank=True,
        editable=False,
    )
    last_error_code = models.CharField(
        _("last delivery error category"),
        max_length=32,
        blank=True,
        default="",
        editable=False,
    )

    class Meta:
        verbose_name = _("verification email delivery")
        verbose_name_plural = _("verification email deliveries")
        constraints = [
            models.UniqueConstraint(
                fields=["user", "recipient_email"],
                condition=models.Q(
                    status__in=["pending", "processing"],
                ),
                name="accounts_verification_email_active_unique",
            ),
        ]
        indexes = [
            models.Index(
                fields=["status", "available_at"],
                name="accounts_verify_email_due_idx",
            ),
        ]


class SecurityEmailJob(models.Model):
    """Deliver account security events and verify a proposed new address."""

    class Kind(models.TextChoices):
        """Distinguish confirmation links from informational notices."""

        EMAIL_CHANGE = "email_change", _("Email change confirmation")
        EMAIL_CHANGED = "email_changed", _("Email changed notification")
        PASSWORD_CHANGED = (
            "password_changed", _("Password changed notification")
        )

    # The existing queue helper requires these delivery-state values.
    Status = VerificationEmailJob.Status

    user = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name="security_email_jobs", editable=False,
    )
    kind = models.CharField(
        max_length=16, choices=Kind.choices, editable=False,
    )
    recipient_email = models.EmailField(
        _("recipient email at request time"), editable=False,
    )
    language = models.CharField(max_length=10, editable=False)
    account_signature = models.CharField(
        _("account state signature"), max_length=64, blank=True,
        default="", editable=False,
    )
    invalidated_at = models.DateTimeField(
        null=True, blank=True, editable=False,
    )
    status = models.CharField(
        _("delivery status"), max_length=12, choices=Status.choices,
        default=Status.PENDING, editable=False,
    )
    attempts = models.PositiveSmallIntegerField(
        _("delivery attempts"), default=0, editable=False,
    )
    available_at = models.DateTimeField(
        _("next delivery attempt"), default=timezone.now, editable=False,
    )
    lease_expires_at = models.DateTimeField(
        _("worker lease expiry"), null=True, blank=True, editable=False,
    )
    created_at = models.DateTimeField(
        _("created at"), auto_now_add=True, editable=False,
    )
    sent_at = models.DateTimeField(
        _("sent at"), null=True, blank=True, editable=False,
    )
    last_error_code = models.CharField(
        _("last delivery error category"), max_length=32,
        blank=True, default="", editable=False,
    )

    class Meta:
        verbose_name = _("security email delivery")
        verbose_name_plural = _("security email deliveries")
        constraints = [
            models.UniqueConstraint(
                fields=["user"],
                condition=models.Q(
                    kind="email_change", invalidated_at__isnull=True,
                ),
                name="accounts_email_change_active_unique",
            ),
        ]
        indexes = [
            models.Index(
                fields=["status", "available_at"],
                name="accounts_security_email_due",
            ),
        ]
