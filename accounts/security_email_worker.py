"""Deliver security emails using the existing leased PostgreSQL queue."""

import logging
from smtplib import SMTPException

from django.utils import timezone

from accounts.account_security import email_change_is_current
from accounts.email_worker import (
    MAX_DELIVERY_ATTEMPTS, RETRY_DELAYS, DeliveryOutcome,
    claim_due_email_job, mark_email_job_sent, send_email_message,
    validate_public_origin,
)
from accounts.models import SecurityEmailJob, User
from accounts.security_emails import build_security_message


logger = logging.getLogger("aether.email_worker")


def _finish(job, **changes):
    """Never overwrite the result of a different or cancelled lease."""
    return bool(SecurityEmailJob.objects.filter(
        pk=job.pk, status=SecurityEmailJob.Status.PROCESSING,
        lease_expires_at=job.lease_expires_at,
    ).update(**changes))


def _retry_or_fail(job, error_code):
    """Retry transport or preparation failures with bounded backoff."""
    if job.attempts >= MAX_DELIVERY_ATTEMPTS:
        updated = _finish(
            job, status=SecurityEmailJob.Status.FAILED,
            lease_expires_at=None, last_error_code=error_code,
        )
        return (
            DeliveryOutcome.FAILED if updated else DeliveryOutcome.LEASE_LOST
        )
    updated = _finish(
        job, status=SecurityEmailJob.Status.PENDING,
        lease_expires_at=None, last_error_code=error_code,
        available_at=timezone.now() + RETRY_DELAYS[job.attempts - 1],
    )
    return DeliveryOutcome.RETRY if updated else DeliveryOutcome.LEASE_LOST


def _deliver(job, origin):
    """Render and deliver outside database locks."""
    try:
        message = build_security_message(job, origin)
    except Exception as exc:  # pylint: disable=broad-exception-caught
        logger.error(
            "security_email.preparation_failed job_id=%s error_type=%s",
            job.pk, type(exc).__name__,
        )
        return _retry_or_fail(job, "preparation")
    try:
        send_email_message(message)
    except (OSError, SMTPException):
        return _retry_or_fail(job, "transport")
    except Exception as exc:  # pylint: disable=broad-exception-caught
        logger.error(
            "security_email.delivery_failed job_id=%s error_type=%s",
            job.pk, type(exc).__name__,
        )
        return _retry_or_fail(job, "delivery")
    if mark_email_job_sent(job, _finish, SecurityEmailJob.Status.SENT):
        return DeliveryOutcome.SENT
    return DeliveryOutcome.LEASE_LOST


def deliver_next_security_email(origin):
    """Send historical notices, but never generate stale confirmation links."""
    public_origin = validate_public_origin(origin)
    job = claim_due_email_job(SecurityEmailJob, lambda row: row)
    if job is None:
        return None
    user = User.objects.filter(pk=job.user_id).first()
    if user is None or (
        job.kind == SecurityEmailJob.Kind.EMAIL_CHANGE
        and not email_change_is_current(job, user)
    ):
        updated = _finish(
            job, status=SecurityEmailJob.Status.CANCELLED,
            lease_expires_at=None, last_error_code="outdated_account",
        )
        return (
            DeliveryOutcome.CANCELLED if updated
            else DeliveryOutcome.LEASE_LOST
        )
    return _deliver(job, public_origin)
