"""Regression tests for email replacement and queued security notices."""

# pylint: disable-next=no-name-in-module
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import close_old_connections, connections
from django.test import Client
from django.urls import reverse
from django.utils import timezone, translation

from accounts.account_security import (
    EMAIL_CHANGE_LIFETIME, cancel_email_change, confirm_email_change,
    email_change_preview, email_change_token, request_email_change,
)
from accounts.email_worker import DeliveryOutcome
from accounts.emails import password_reset_path_for_user
from accounts.models import (
    PasswordResetEmailJob, SecurityEmailJob, User, VerificationEmailJob,
)
from accounts.password_reset import request_password_reset_email
from accounts.security_email_worker import deliver_next_security_email
from accounts.tokens import password_reset_token


pytestmark = pytest.mark.django_db
PASSWORD = "Example-Current-Password-415!"
NEW_PASSWORD = "Example-Replacement-Password-982!"
ORIGIN = "http://testserver"
OLD_EMAIL = "original@example.test"
NEW_EMAIL = "replacement@example.test"


@pytest.fixture(name="member")
def create_member():
    """Create a verified account with a usable password."""
    return User.objects.create_user(
        username="security-member", email=OLD_EMAIL, password=PASSWORD,
        email_verification_required=True, verified_email=OLD_EMAIL,
    )


def _request(member, email=NEW_EMAIL):
    """Create a proposal through the transactional service."""
    return request_email_change(member.pk, email, PASSWORD)


def _link(job):
    """Generate the same local route used by the worker."""
    job.refresh_from_db()
    return reverse("email_change_confirm", kwargs={
        "job_id": job.pk, "token": email_change_token(job),
    })


def test_email_change_flow(client, member):
    """Keep the original address until an authenticated confirmation POST."""
    client.force_login(member)
    reset_token = default_token_generator.make_token(member)
    request_password_reset_email(OLD_EMAIL)
    VerificationEmailJob.objects.create(
        user=member, recipient_email=OLD_EMAIL,
    )
    response = client.post(reverse("email_change"), {
        "new_email": NEW_EMAIL, "password": PASSWORD,
    }, HTTP_ACCEPT_LANGUAGE="uk")
    assert response.url == reverse("profile")
    member.refresh_from_db()
    assert member.email == OLD_EMAIL
    assert member.verified_email == OLD_EMAIL
    job = SecurityEmailJob.objects.get()
    assert job.language == "uk"
    assert job.status == SecurityEmailJob.Status.PENDING
    assert not mail.outbox
    assert deliver_next_security_email(ORIGIN) == DeliveryOutcome.SENT
    link = _link(job)
    assert mail.outbox[0].to == [NEW_EMAIL]
    assert ORIGIN + link in mail.outbox[0].body
    assert (
        mail.outbox[0].subject == "Підтвердьте нову електронну адресу Aether"
    )
    assert '<html lang="uk">' in mail.outbox[0].alternatives[0].content
    preview = client.get(link)
    assert preview.status_code == 200
    assert preview.context["job"].pk == job.pk
    assert preview["Referrer-Policy"] == "no-referrer"
    assert "no-store" in preview["Cache-Control"]
    member.refresh_from_db()
    assert member.email == OLD_EMAIL
    response = client.post(link)
    assert response.url == reverse("profile")
    member.refresh_from_db()
    assert member.email == member.verified_email == NEW_EMAIL
    assert member.is_email_verified
    assert not default_token_generator.check_token(member, reset_token)
    assert PasswordResetEmailJob.objects.get().status == "cancelled"
    assert VerificationEmailJob.objects.get().status == "cancelled"
    job.refresh_from_db()
    assert job.invalidated_at is not None
    assert client.get(link).context["job"] is None
    assert client.post(link).url == reverse("profile")
    notice = SecurityEmailJob.objects.get(kind="email_changed")
    assert notice.recipient_email == OLD_EMAIL
    assert notice.language == "uk"
    assert deliver_next_security_email(ORIGIN) == DeliveryOutcome.SENT
    assert mail.outbox[1].to == [OLD_EMAIL]
    assert NEW_EMAIL not in mail.outbox[1].body
    assert client.get(reverse("profile")).status_code == 200


@pytest.mark.parametrize("address", [OLD_EMAIL.upper(), "taken@example.test"])
def test_reject_same_or_taken_address(member, address):
    """Reject case-insensitive conflicts without reserving another address."""
    User.objects.create_user(
        username="other-member", email="taken@example.test",
    )
    with pytest.raises(ValidationError):
        _request(member, address)
    assert not SecurityEmailJob.objects.exists()


def test_wrong_password_and_inactive_account(member):
    """Require reauthentication and a currently active account."""
    with pytest.raises(ValidationError):
        request_email_change(member.pk, NEW_EMAIL, "invalid-password")
    member.is_active = False
    member.save(update_fields=["is_active"])
    with pytest.raises(ValidationError):
        _request(member)
    assert not SecurityEmailJob.objects.exists()


def test_request_requires_session_csrf_and_limits_attempts(client, member):
    """Reject anonymous and cross-site requests and bound password guesses."""
    url = reverse("email_change")
    data = {"new_email": NEW_EMAIL, "password": "wrong-password"}
    assert client.post(url, data).url.startswith("/login/?next=")
    browser = Client(enforce_csrf_checks=True)
    browser.force_login(member)
    assert browser.post(url, data).status_code == 403
    client.force_login(member)
    for _attempt in range(5):
        response = client.post(url, data)
        assert response.context["form"].non_field_errors()
    response = client.post(url, data)
    assert response.status_code == 429
    assert response["Retry-After"]
    assert not SecurityEmailJob.objects.exists()


def test_confirmation_requires_matching_session_and_csrf(client, member):
    """Never redirect anonymous token URLs through the login next parameter."""
    job = _request(member)
    link = _link(job)
    assert client.get(link).context["job"] is None
    assert client.post(link).url == reverse("login")
    other = User.objects.create_user(
        username="other-member", email="other@example.test", password=PASSWORD,
    )
    client.force_login(other)
    assert client.get(link).context["job"] is None
    assert client.post(link).url == reverse("profile")
    browser = Client(enforce_csrf_checks=True)
    browser.force_login(member)
    assert browser.post(link).status_code == 403
    member.refresh_from_db()
    assert member.email == OLD_EMAIL


def test_cancel_and_replace_proposal(client, member):
    """Replacement and cancellation invalidate previous links."""
    client.force_login(member)
    first = _request(member)
    first_link = _link(first)
    second = _request(member, "another@example.test")
    second_link = _link(second)
    first.refresh_from_db()
    assert first.invalidated_at is not None
    assert first.status == "cancelled"
    assert client.get(first_link).context["job"] is None
    profile = client.get(reverse("profile"))
    assert profile.context["pending_email_change"].pk == second.pk
    assert client.get(reverse("email_change_cancel")).status_code == 405
    response = client.post(reverse("email_change_cancel"))
    assert response.url == reverse("profile")
    assert client.get(second_link).context["job"] is None
    assert (
        client.get(reverse("profile")).context["pending_email_change"] is None
    )


@pytest.mark.parametrize(
    "change", ["expired", "password", "inactive", "email"],
)
def test_stale_confirmation_cannot_be_used(member, change):
    """Reject expired links and changes to the account after the request."""
    job = _request(member)
    token = email_change_token(job)
    if change == "expired":
        SecurityEmailJob.objects.filter(pk=job.pk).update(
            created_at=(
                timezone.now() - EMAIL_CHANGE_LIFETIME - timedelta(seconds=1)
            ),
        )
        job.refresh_from_db()
        token = email_change_token(job)
    elif change == "password":
        member.set_password(NEW_PASSWORD)
        member.save(update_fields=["password"])
    elif change == "inactive":
        member.is_active = False
        member.save(update_fields=["is_active"])
    else:
        member.email = "changed@example.test"
        member.save(update_fields=["email"])
    assert email_change_preview(member, job.pk, token) is None
    assert not confirm_email_change(member.pk, job.pk, token)
    assert deliver_next_security_email(ORIGIN) == DeliveryOutcome.CANCELLED
    assert not mail.outbox


def test_conflict_created_after_request(member):
    """Recheck uniqueness when the verified address is actually saved."""
    job = _request(member)
    User.objects.create_user(username="other-member", email=NEW_EMAIL.upper())
    assert not confirm_email_change(member.pk, job.pk, email_change_token(job))
    member.refresh_from_db()
    assert member.email == OLD_EMAIL


def test_password_change_queues_notice(client, member):
    """Preserve Django's password semantics while creating a durable notice."""
    client.force_login(member)
    proposal = _request(member)
    response = client.post(reverse("password_change"), {
        "old_password": PASSWORD, "new_password1": NEW_PASSWORD,
        "new_password2": NEW_PASSWORD,
    }, HTTP_ACCEPT_LANGUAGE="pl")
    assert response.url == reverse("profile")
    proposal.refresh_from_db()
    assert proposal.invalidated_at is not None
    notice = SecurityEmailJob.objects.get(kind="password_changed")
    assert notice.recipient_email == OLD_EMAIL
    assert notice.language == "pl"
    assert not mail.outbox
    assert deliver_next_security_email(ORIGIN) == DeliveryOutcome.SENT
    assert mail.outbox[0].subject == "Hasło do Aether zostało zmienione"
    assert NEW_PASSWORD not in mail.outbox[0].body


def test_successful_password_reset_queues_notice(client, member):
    """Notify on completed anonymous reset, not the initial request."""
    request_password_reset_email(OLD_EMAIL)
    assert not SecurityEmailJob.objects.exists()
    start = client.get(password_reset_path_for_user(member))
    assert start.status_code == 302
    response = client.post(start.url, {
        "new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD,
    })
    assert response.url == reverse("password_reset_complete")
    notice = SecurityEmailJob.objects.get(kind="password_changed")
    assert notice.recipient_email == OLD_EMAIL


def test_legacy_unverified_address_receives_no_security_notice(client, member):
    """Do not disclose password activity to a never-confirmed mailbox."""
    member.verified_email = ""
    member.email_verification_required = False
    member.save(update_fields=[
        "verified_email", "email_verification_required",
    ])
    client.force_login(member)
    response = client.post(reverse("password_change"), {
        "old_password": PASSWORD, "new_password1": NEW_PASSWORD,
        "new_password2": NEW_PASSWORD,
    })
    assert response.status_code == 302
    assert not SecurityEmailJob.objects.exists()


def test_worker_retries_and_restores_language(member):
    """Use shared leases and bounded retries without leaking locale."""
    with translation.override("pl"):
        job = _request(member)
    with translation.override("en-gb"):
        with patch(
            "accounts.security_email_worker.send_email_message",
            side_effect=OSError,
        ):
            assert deliver_next_security_email(ORIGIN) == DeliveryOutcome.RETRY
        assert translation.get_language() == "en-gb"
    job.refresh_from_db()
    assert job.status == "pending"
    assert job.attempts == 1
    assert job.last_error_code == "transport"
    assert deliver_next_security_email(ORIGIN) is None
    SecurityEmailJob.objects.filter(pk=job.pk).update(
        available_at=timezone.now(),
    )
    call_command(
        "process_security_email_queue", once=True, public_origin=ORIGIN,
    )
    assert mail.outbox[0].to == [NEW_EMAIL]
    assert '<html lang="pl">' in mail.outbox[0].alternatives[0].content


def test_explicit_service_cancellation_is_idempotent(member):
    """Cancellation never requires an existing job."""
    cancel_email_change(member.pk)
    job = _request(member)
    cancel_email_change(member.pk)
    cancel_email_change(member.pk)
    job.refresh_from_db()
    assert job.invalidated_at is not None


def test_invalid_token_does_not_consume_proposal(member):
    """An arbitrary token must not change or invalidate the pending request."""
    job = _request(member)
    assert not confirm_email_change(member.pk, job.pk, "invalid-token")
    job.refresh_from_db()
    assert job.invalidated_at is None
    assert confirm_email_change(member.pk, job.pk, email_change_token(job))


def test_unverified_previous_address_does_not_receive_notice(member):
    """Change email without notifying an unverified former mailbox."""
    member.verified_email = ""
    member.email_verification_required = False
    member.save(update_fields=[
        "verified_email", "email_verification_required",
    ])
    job = _request(member)
    assert confirm_email_change(member.pk, job.pk, email_change_token(job))
    member.refresh_from_db()
    assert member.email == NEW_EMAIL
    assert member.is_email_verified
    assert not SecurityEmailJob.objects.filter(kind="email_changed").exists()


@pytest.mark.parametrize(
    ("target", "error", "category"),
    [
        ("build_security_message", ValueError, "preparation"),
        ("send_email_message", RuntimeError, "delivery"),
        ("send_email_message", OSError, "transport"),
    ],
)
def test_worker_terminal_failures(member, target, error, category):
    """Bound retries and record only non-sensitive error categories."""
    job = _request(member)
    SecurityEmailJob.objects.filter(pk=job.pk).update(attempts=4)
    with patch(f"accounts.security_email_worker.{target}", side_effect=error):
        assert deliver_next_security_email(ORIGIN) == DeliveryOutcome.FAILED
    job.refresh_from_db()
    assert job.status == "failed"
    assert job.attempts == 5
    assert job.last_error_code == category


def test_worker_does_not_overwrite_cancelled_lease(member):
    """A cancellation during SMTP cannot restore an invalidated request."""
    job = _request(member)
    with patch(
        "accounts.security_email_worker.send_email_message",
        side_effect=lambda _message: cancel_email_change(member.pk),
    ):
        assert (
            deliver_next_security_email(ORIGIN) == DeliveryOutcome.LEASE_LOST
        )
    job.refresh_from_db()
    assert job.status == "cancelled"
    assert job.invalidated_at is not None


def test_return_to_previous_email_does_not_revive_reset_token(member):
    """A confirmed change creates a lasting reset-token boundary."""
    old_token = default_token_generator.make_token(member)
    first = _request(member)
    assert confirm_email_change(member.pk, first.pk, email_change_token(first))
    member.refresh_from_db()
    second = _request(member, OLD_EMAIL)
    assert confirm_email_change(
        member.pk, second.pk, email_change_token(second),
    )
    member.refresh_from_db()
    assert member.email == OLD_EMAIL
    assert not password_reset_token.check_token(member, old_token)
    assert password_reset_token.check_token(
        member, password_reset_token.make_token(member),
    )


@pytest.mark.django_db(transaction=True)
def test_concurrent_confirmations_cannot_claim_same_address(member):
    """The database uniqueness constraint resolves a competing confirmation."""
    other = User.objects.create_user(
        username="other-member", email="other@example.test", password=PASSWORD,
    )
    proposals = [_request(member), _request(other)]

    def confirm(job):
        close_old_connections()
        try:
            return confirm_email_change(
                job.user_id, job.pk, email_change_token(job),
            )
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(confirm, proposals))
    assert sum(results) == 1
    assert User.objects.filter(email__iexact=NEW_EMAIL).count() == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_replays_consume_confirmation_only_once(member):
    """The user row lock serialises duplicate confirmation submissions."""
    job = _request(member)
    token = email_change_token(job)

    def confirm():
        close_old_connections()
        try:
            return confirm_email_change(member.pk, job.pk, token)
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(confirm)
        second = pool.submit(confirm)
        results = [first.result(), second.result()]
    assert sum(results) == 1
    assert SecurityEmailJob.objects.filter(kind="email_changed").count() == 1


def test_new_address_replaces_login_identifier(client, member):
    """Only the confirmed address becomes the new login identifier."""
    job = _request(member)
    assert confirm_email_change(member.pk, job.pk, email_change_token(job))
    denied = client.post(reverse("login"), {
        "username": OLD_EMAIL, "password": PASSWORD,
    })
    assert denied.status_code == 200
    allowed = client.post(reverse("login"), {
        "username": NEW_EMAIL, "password": PASSWORD,
    })
    assert allowed.status_code == 302
    assert client.get(reverse("profile")).status_code == 200


def test_cancel_requires_csrf(member):
    """An external site cannot cancel the user's pending change."""
    job = _request(member)
    browser = Client(enforce_csrf_checks=True)
    browser.force_login(member)
    assert browser.post(reverse("email_change_cancel")).status_code == 403
    job.refresh_from_db()
    assert job.invalidated_at is None
