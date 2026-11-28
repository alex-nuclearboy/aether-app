Profile and email verification
==============================

Scope
-----

The authenticated account profile is available at ``/profile/``. The page
shows the current username and email address and the computed
``is_email_verified`` status. The displayed account details are read-only;
username editing is not implemented. Separate authenticated actions link to
``/profile/change-email/`` and ``/profile/change-password/``. The profile
shows a current pending email proposal and provides a POST-only cancellation
action. The profile and account-security pages prevent caching. Registration
POST is available only when the development/test flag is enabled. Authenticated users can request verification from their profiles;
public registration remains disabled in production. Public email resend and
pre-verification correction are available independently of the registration
gate. Neither route grants a signed-in session or edits a verified profile.

The shared header links to the profile only for authenticated users.
Django Admin retains its standard appearance and account management UI.

Password change
---------------

Authenticated users can follow ``Change password`` from their profile to
``/profile/change-password/``. The CSRF-protected Django
``PasswordChangeView`` checks the current password, validates the new one
with the configured password validators, and requires confirmation. A
successful change returns to the profile with a translated success message.
Django preserves the initiating session, while other existing sessions become
invalid because they retain the previous password-authentication hash.
Previously generated password-reset tokens become invalid when the password
changes, and queued reset jobs are cancelled if their recorded account state
no longer matches at delivery. A successful change or completed public reset
also invalidates any outstanding email-change proposal and queues a security
notification to the verified current address in the password transaction.
The notification is informational, contains no credentials or reset link,
and does not require an additional email confirmation. Password changes
continue to require the existing password; forgotten-password recovery
continues to use the valid reset link. No notification is sent to an
unverified legacy address.

Email delivery
--------------

An unverified user may submit a CSRF-protected POST request to
``/profile/verify-email/`` to request a verification message. The endpoint
never accepts a recipient address from the browser: it reloads the account
from PostgreSQL and uses its current ``email`` field. It does not send
verification messages to addresses that are already confirmed.

``accounts.email_outbox.queue_verification_email()`` stores a pending
``VerificationEmailJob`` in PostgreSQL without contacting SMTP. The job stores
the intended recipient, not a verification token or rendered message.
``accounts.email_worker`` generates the token and renders plain-text and HTML
bodies immediately before delivery. It uses Django's configured ``MAILERS``
backend: the console backend locally and SMTP (Mailjet) in production.
Before constructing a message, the worker cancels a queued job if the
account is inactive. This does not change account activation or email
verification state. Deactivation after this check may still overlap with
SMTP delivery already in progress.

The user row is locked while the job and account-level
``email_verification_sent_at`` timestamp are saved in one transaction.
An already active job for the same account and recipient is not duplicated.
After a job has completed, the timestamp enforces a 60-second cooldown between
requests. Transport failures and unexpected token, template or mail-backend
errors are retried with bounded delays and at most five attempts. Only a
non-sensitive error category is stored; exception messages and generated
verification URLs are never saved in the job. These errors do not clear the
original reservation. This timestamp does not represent verified ownership.

Verification link origin
------------------------

The worker builds verification URLs from the explicit trusted
``--public-origin`` argument and the generated confirmation path, not from
incoming ``Host`` headers or ``request.build_absolute_uri()``. Development
may use ``http://127.0.0.1:8000``; production requires a verified public HTTPS
origin. Check the link in both the plain-text and HTML message bodies.

Production proxy and client-IP settings require a separate deployment review.
The worker origin setting does not establish trust in forwarded HTTP headers.

Link confirmation
-----------------

The link targets ``/email/verify/<uidb64>/<token>/``. An unauthenticated
recipient may open the confirmation page. The staged registration workflow
reuses this endpoint. GET only validates the link and displays a form.
A CSRF-protected POST calls the existing ``verify_email()`` service, which
re-reads the user with a PostgreSQL row lock and records the current address
in ``verified_email``. Previously consumed, expired, malformed, or stale
links cannot confirm an email address.

The response redirects to ``/email/verification-result/`` after POST so the
token is removed from the visible browser address. Verification pages are not
cached and set ``Referrer-Policy: origin``. The project's HTTP request
logger masks the user identifier and token in confirmation paths, including
requests redirected before URL resolution and malformed confirmation paths.
Configured Django and application log formatters also redact sensitive
confirmation paths in formatted messages. Reverse proxies, unmanaged servers
and hosting access logs require separate protection against sensitive paths.

Confirming an email address never changes ``is_active``, permissions, or the
user's authenticated session. Existing accounts created through Django Admin
or ``createsuperuser`` may continue to sign in while unverified, as previously
agreed. Accounts with ``email_verification_required=True`` cannot sign in
until their current email is verified. This policy is enforced in the
username-or-email backend and is independent of ``is_active``.

Authenticated email change
--------------------------

The authenticated ``/profile/change-email/`` form requires the current
password and a new, syntactically valid address. Its POST is CSRF-protected
and consumes one of five submissions per account per fixed UTC hour before
checking the password. An address already held by any account, including the
same account case-insensitively, is rejected. The proposed address is not
reserved as a login identifier. The current email and verification state do
not change when the request is queued.

``accounts.account_security.request_email_change()`` locks the account and
invalidates earlier proposals before creating a ``SecurityEmailJob``. The
job records the proposed recipient, an HMAC of current account state and the
request language; no bearer token or password is stored. The worker derives
a token bound to the job and account. A proposal expires 24 hours after its
creation, regardless of the delivery time. An unsuccessful delivery can be
replaced by another valid request subject to the limit. The profile's
``/profile/change-email/cancel/`` POST invalidates the proposal without
altering the current address.

The link targets ``/email/change/confirm/<job_id>/<token>/``. A recipient
must sign in to the account that requested the change and reopen the link
if necessary. The anonymous GET does not disclose the proposed address or
redirect to login with the sensitive URL as ``next``. An authenticated GET
only previews the valid proposal. A CSRF-protected POST checks the token,
expiry, ownership and account state again inside a user-row-locked
transaction. A case-insensitive uniqueness check and database constraint
protect against conflicts, including another account claiming the proposed
address before confirmation. Invalid or consumed links do not edit the
account. POST redirects to the token-free profile or login page.

Successful confirmation changes ``email`` and ``verified_email`` together,
resets the old verification-request timestamp, records ``email_changed_at``,
invalidates the proposal and cancels active old-recipient verification/reset
jobs atomically. The reset-token generator includes the most recent email
change time when present, preventing an old reset link from becoming valid
if the account returns to the previous address. The password and session
hash are not changed by an email change, so existing sessions remain valid.
The registration-time verification requirement and account activation are
not altered. The previous address receives a notification only if it was
verified; legacy unverified addresses do not receive security notices.

The confirmation route prevents caching and sets
``Referrer-Policy: no-referrer``. The language selector may return to a token-free page because
no referrer is available; reopen the original confirmation link afterwards.
The HTTP middleware and configured formatters mask the entire confirmation
path suffix, including early redirects and malformed paths. External access
logs require independent protection.

Security notifications
----------------------

The ``SecurityEmailJob`` outbox and ``process_security_email_queue`` worker
handle new-address confirmations, completed email-change notices and
completed password-change/reset notices. Informational notices use the
verified recipient at the time of the event; no new email address or
password is included. The worker uses the saved language in
``translation.override()`` and restores its prior translation context.
The original verification and password-reset queues still use their own
worker locale. Each queue is independent and uses the same bounded leasing,
retry and trusted-origin infrastructure. Security messages are queued in the
same transaction as the associated account changes; transport failures do
not undo a committed change. A message already in SMTP transport can overlap
with cancellation or another change, but stale confirmation links cannot be
consumed. Delivery is at least once, not exactly once.

Administrative account edits remain separate from these application
workflows; the new security notification and reset-token boundary are applied
by the authenticated email-change service and application password views.

Staged registration POST creates the unverified account and its outbox job
in the same transaction, without changing ``is_active``. If enqueuing fails,
the account creation is rolled back. The result page confirms queuing, not
SMTP acceptance or final delivery. The worker handles delivery failures and
retries separately. Registration POST already has a per-IP request limit;
public resend and pre-verification correction are implemented with neutral
responses and separate rate limits. Production registration nevertheless
remains disabled pending deployment and security safeguards.
