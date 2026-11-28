"""Render security notifications using the locale stored in each job."""

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext as _

from accounts.account_security import email_change_token
from accounts.models import SecurityEmailJob


def build_security_message(job, origin):
    """Build multipart messages, including a link only for confirmation."""
    with translation.override(job.language):
        if job.kind == SecurityEmailJob.Kind.EMAIL_CHANGE:
            subject = _("Confirm your new Aether email address")
            path = reverse("email_change_confirm", kwargs={
                "job_id": job.pk, "token": email_change_token(job),
            })
            context = {
                "heading": subject,
                "message": _(
                    "Confirm your new email address using this link."
                ),
                "confirmation_url": origin + path,
            }
        elif job.kind == SecurityEmailJob.Kind.EMAIL_CHANGED:
            subject = _("Your Aether email address has changed")
            context = {
                "heading": subject,
                "message": _(
                    "The email address on your Aether account has changed."
                ),
            }
        elif job.kind == SecurityEmailJob.Kind.PASSWORD_CHANGED:
            subject = _("Your Aether password has changed")
            context = {
                "heading": subject,
                "message": _(
                    "The password on your Aether account has changed."
                ),
            }
        else:
            raise ValueError("Unknown security email kind.")
        message = EmailMultiAlternatives(
            subject=subject,
            body=render_to_string("accounts/email/security.txt", context),
            to=[job.recipient_email],
        )
        message.attach_alternative(
            render_to_string("accounts/email/security.html", context),
            "text/html",
        )
        return message
