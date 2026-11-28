"""Transactional changes to verified account addresses and security notices."""

from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import check_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone, translation
from django.utils.crypto import constant_time_compare, salted_hmac
from django.utils.translation import gettext as _
from django.views.decorators.debug import sensitive_variables

from accounts.models import (
    PasswordResetEmailJob, SecurityEmailJob, User, VerificationEmailJob,
)


EMAIL_CHANGE_LIFETIME = timedelta(hours=24)


def security_language():
    """Record the request locale rather than the worker's default locale."""
    language = translation.get_language()
    return language if language in dict(settings.LANGUAGES) else "en-gb"


def _account_signature(user):
    """Bind a proposed address to the current account, not its last login."""
    return salted_hmac(
        "accounts.email_change.state.v1",
        f"{user.pk}\0{user.password}\0{user.email}\0{user.verified_email}"
        f"\0{user.email_changed_at}",
        algorithm="sha256",
    ).hexdigest()


def email_change_token(job):
    """Derive a confirmation secret without storing a bearer token."""
    return salted_hmac(
        "accounts.email_change.confirmation.v1",
        f"{job.pk}\0{job.user_id}\0{job.recipient_email}\0"
        f"{job.account_signature}\0{job.created_at.isoformat()}",
        algorithm="sha256",
    ).hexdigest()


def email_change_is_current(job, user):
    """Check expiry, ownership, account state and irreversible invalidation."""
    return (
        job.kind == SecurityEmailJob.Kind.EMAIL_CHANGE
        and job.user_id == user.pk
        and user.is_active
        and job.invalidated_at is None
        and timezone.now() < job.created_at + EMAIL_CHANGE_LIFETIME
        and constant_time_compare(
            job.account_signature, _account_signature(user),
        )
    )


def _invalidate_email_changes(user):
    """Invalidate links, including those already sent or in transport."""
    jobs = SecurityEmailJob.objects.filter(
        user=user, kind=SecurityEmailJob.Kind.EMAIL_CHANGE,
        invalidated_at__isnull=True,
    )
    jobs.filter(status__in=[
        SecurityEmailJob.Status.PENDING, SecurityEmailJob.Status.PROCESSING,
    ]).update(
        status=SecurityEmailJob.Status.CANCELLED, lease_expires_at=None,
        last_error_code="outdated_account",
    )
    jobs.update(invalidated_at=timezone.now())


@transaction.atomic
@sensitive_variables("password")
def request_email_change(user_id, new_email, password):
    """Authenticate again and queue a replacement address, not a mutation."""
    user = User.objects.select_for_update().filter(pk=user_id).first()
    if (
        user is None or not user.is_active
        or not check_password(password, user.password)
    ):
        raise ValidationError(_("The current password is incorrect."))
    if user.email.casefold() == new_email.casefold():
        raise ValidationError(_("Enter a different email address."))
    if User.objects.filter(email__iexact=new_email).exists():
        raise ValidationError(_("This email address is unavailable."))
    _invalidate_email_changes(user)
    return SecurityEmailJob.objects.create(
        user=user, kind=SecurityEmailJob.Kind.EMAIL_CHANGE,
        recipient_email=new_email, language=security_language(),
        account_signature=_account_signature(user),
    )


def email_change_preview(user, job_id, token):
    """Resolve only the signed-in user's still-valid confirmation."""
    job = SecurityEmailJob.objects.filter(pk=job_id, user=user).first()
    if (
        job is not None and email_change_is_current(job, user)
        and constant_time_compare(email_change_token(job), token)
    ):
        return job
    return None


def _cancel_old_deliveries(user):
    """Cancel pending verification and reset jobs for the former address."""
    for model in (VerificationEmailJob, PasswordResetEmailJob):
        model.objects.filter(
            user=user, status__in=[
                model.Status.PENDING, model.Status.PROCESSING,
            ],
        ).update(
            status=model.Status.CANCELLED, lease_expires_at=None,
            last_error_code="email_changed",
        )


@transaction.atomic
def confirm_email_change(user_id, job_id, token):
    """Consume the link and atomically commit the newly verified address."""
    user = User.objects.select_for_update().filter(pk=user_id).first()
    if user is None:
        return False
    job = email_change_preview(user, job_id, token)
    if job is None:
        return False
    if User.objects.filter(email__iexact=job.recipient_email).exists():
        return False
    previous_email = user.email if user.is_email_verified else None
    user.email = user.verified_email = job.recipient_email
    user.email_verification_sent_at = None
    user.email_changed_at = timezone.now()
    try:
        with transaction.atomic():
            user.save(update_fields=[
                "email", "verified_email", "email_verification_sent_at",
                "email_changed_at",
            ])
    except IntegrityError as exc:
        # Only a recognised uniqueness race is a recoverable conflict.
        diagnostic = getattr(exc.__cause__, "diag", None)
        constraint = getattr(diagnostic, "constraint_name", None)
        if constraint not in {
            "accounts_user_email_key", "accounts_user_email_ci_unique",
        }:
            raise
        return False
    _invalidate_email_changes(user)
    _cancel_old_deliveries(user)
    if previous_email:
        SecurityEmailJob.objects.create(
            user=user, kind=SecurityEmailJob.Kind.EMAIL_CHANGED,
            recipient_email=previous_email, language=job.language,
        )
    return True


@transaction.atomic
def cancel_email_change(user_id):
    """Cancel a pending proposal without editing the verified address."""
    user = User.objects.select_for_update().filter(pk=user_id).first()
    if user is not None:
        _invalidate_email_changes(user)


def queue_password_changed_notice(user):
    """Record a password event inside the caller's password transaction."""
    _invalidate_email_changes(user)
    if user.is_email_verified:
        SecurityEmailJob.objects.create(
            user=user, kind=SecurityEmailJob.Kind.PASSWORD_CHANGED,
            recipient_email=user.email, language=security_language(),
        )
