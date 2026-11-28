Authentication
==============

Aether uses a custom user model based on Django's ``AbstractUser`` and
a custom authentication backend based on ``ModelBackend``.

Account identifiers
-------------------

Users can authenticate using either their username or email address.

The authentication backend receives the identifier through Django's
standard ``username`` credential.

Identifiers containing ``@`` are resolved through ``email__iexact``.
Other identifiers are resolved through ``username__iexact``.

Both lookups are case-insensitive. The original casing of stored
identifiers is preserved.

The username validation rules prohibit ``@`` in usernames.
Database-level case-insensitive unique constraints prevent ambiguous
matches.

User creation and email validation
----------------------------------

Every Aether user account requires an email address. The ``User`` model uses
``AetherUserManager`` from ``accounts/managers.py`` as its default manager.
The manager rejects missing, blank, malformed, and excessively long email
addresses during ``create_user()``, ``create_superuser()``,
``acreate_user()``, and ``acreate_superuser()``. It uses Django's standard
``EmailField`` validation and preserves the usual email-domain normalisation.

Django administration uses its standard user forms. The configured add form
includes a required email field, which is validated before saving. The
``createsuperuser`` management command also requires an email address.

PostgreSQL enforces email uniqueness without regard to letter case and rejects
empty or whitespace-only email values. These database constraints apply to
direct ORM writes, including operations that bypass the user manager. They do
not validate complete email syntax: ``save()``, ``objects.create()``, and
``QuerySet.update()`` do not automatically run model field validation.

Model field labels, project-defined validation messages, and the additional
Django Admin fieldset label use Django's translation mechanisms; extracted
project messages are translated through the Ukrainian and Polish catalogues.

These checks validate address format and presence, **not ownership**. Email
ownership is confirmed separately using a verification link and a
CSRF-protected confirmation form. Staged registration submission can create
an unverified account and trigger email delivery in development or tests,
when explicitly enabled. Django Admin and ``createsuperuser`` do not
automatically send verification messages.

Public registration validation and gated submission
---------------------------------------------------

``AetherRegistrationForm`` extends Django's ``UserCreationForm``. It uses
Aether's username model validator and the standard Django password validators
and password-confirmation rules. Django already checks username uniqueness
case-insensitively; the form also checks email uniqueness with
``email__iexact`` and preserves email-domain normalisation.

The form saves public registration accounts with
``email_verification_required=True`` and an initially unverified email.
``accounts.registration.create_registration_user`` is the supported
transactional account-creation entry point. It catches only recognised
PostgreSQL username/email uniqueness violations that occur after successful
form validation and raises field-specific ``ValidationError`` errors (code
``unique``). The registration view uses ``form.add_error(None, error)`` to
show these at the appropriate fields. Unrelated database failures are not
misreported as duplicate identifiers.

The public ``/register/`` route displays the form on GET. With
``AETHER_REGISTRATION_ENABLED=False`` (the default), submission remains
disabled and POST returns HTTP 405. When enabled in development or tests,
POST validates the form and creates an unverified account together with an
outbox delivery job in one PostgreSQL transaction. SMTP does not run during
HTTP registration. If job creation fails, the account transaction rolls back.
No automatic sign-in occurs; success redirects to the token-free
``/register/check-email/`` page, which confirms queuing rather than delivery.
The separate worker performs SMTP and applies bounded retries to transport
failures and unexpected message preparation or delivery errors without
storing exception messages or token URLs. Anonymous users can request a new
link through ``/register/resend/``.

The PostgreSQL-backed counter service enforces a limit of ten registration
POST attempts per client IP address per fixed UTC hour. The allowance is
consumed before form validation, so invalid submissions count as attempts.
Exhausted allowances return HTTP 429 with ``Retry-After`` and
``Cache-Control: no-store``; an unresolved client IP address fails closed with
HTTP 503. The existing ``infrastructure.request.get_client_ip`` resolver is
used; the public endpoint does not parse forwarded headers independently.
GET requests, authenticated redirects, and disabled registration do not
consume an allowance. The management command
``prune_public_request_counters`` can remove expired records, but production
scheduling is not yet configured. Public resend uses separate limits of ten
POST attempts per client IP and three per email per fixed UTC hour. Requests
for unknown, verified or ineligible accounts have the same public result.
IP exhaustion returns HTTP 429; email allowance exhaustion remains neutral.
Registration, profile, public resend and pre-verification email correction
enqueue jobs without HTTP SMTP. Worker deployment and final proxy/IP
verification remain production prerequisites.
Production still rejects enabling registration; Admin and CLI behaviour is
unchanged.

Email verification state
------------------------

The ``User`` model stores the last explicitly verified address in
``verified_email``. New accounts have an empty value and are therefore
unverified. The read-only ``is_email_verified`` property returns ``True``
only when ``verified_email`` is non-empty and matches the user's current
``email`` case-insensitively. Changing ``email`` to a different address makes
this property ``False`` without requiring custom ``save()`` logic.

Email ownership verification is separate from Django's ``is_active`` flag.
When an account has ``email_verification_required=True``, authentication
requires both ``is_active`` and a currently verified email address. Accounts
without that requirement can sign in while unverified. Confirming an email
does not activate a disabled account or create a login session. The
``verified_email`` field is excluded from ordinary model forms.

No email is verified automatically by account creation. Aether provides
a dedicated token generator and a server-side verification service. The
service validates the token and persists the current email address in
``verified_email`` without modifying ``is_active``. Queued verification
messages are cancelled by the worker if the account is inactive when the
worker checks it; a previously issued token can still be confirmed without
activating the account.

The authenticated profile displays the current email and its verification
status. Unverified users can request a verification message, and the public
confirmation endpoint allows verification without signing in. Staged POST
registration creates unverified accounts when enabled in development or
tests. Public resend and never-verified registration email correction are
available without sign-in. Editing an authenticated profile remains future
work.

Email verification tokens
-------------------------

``accounts.tokens.EmailVerificationTokenGenerator`` extends Django's
``PasswordResetTokenGenerator`` with a separate key salt and a token hash
bound to the user's primary key, password, current email address, verified
email address, and token timestamp.

Tokens expire according to Django's ``PASSWORD_RESET_TIMEOUT`` setting.
Changing the account password or email invalidates an existing token.
Successful verification changes ``verified_email`` and invalidates the
previous token.

``accounts.email_verification.verify_email`` validates the token while
holding a PostgreSQL row lock inside an atomic transaction. Invalid,
expired, previously consumed, or mismatched tokens do not modify the
account. Email verification does not activate inactive accounts.

The verification workflow uses this service from the public confirmation
endpoint. Opening a valid link on GET does not modify the account; a
CSRF-protected POST performs verification.

Email verification sign-in policy
---------------------------------

The non-editable ``User.email_verification_required`` field is ``False`` by
default. Accounts created through Django Admin, ``createsuperuser``, or the
ordinary ``create_user()`` API retain the current behaviour: lack of email
verification alone does not prevent login.

``UsernameOrEmailBackend.user_can_authenticate()`` first applies Django's
standard active-account check and then rejects accounts for which
``email_verification_required`` is ``True`` and ``is_email_verified`` is
``False``. This applies to both username and email sign-in, synchronously and
asynchronously. Django Axes continues to enforce its existing lockout policy.
The login form displays the same neutral invalid-credentials message and does
not reveal the verification requirement to unauthenticated visitors.

The staged public-registration flow creates accounts with
``email_verification_required=True``. On successful email confirmation,
``verify_email()`` updates ``verified_email``; the backend then permits login
without changing ``is_active`` or automatically authenticating the user.
This requirement is persistent: if the current email later becomes
unverified, login is blocked again until it is confirmed. The authenticated
email-change service preserves the current address until the replacement is
verified, then updates both ``email`` and ``verified_email`` atomically.

The registration form, transactional creation service and gated POST/email
workflow, public resend and username/password-based email correction are
implemented. Final production safeguards remain pending; production
registration activation is prohibited.

Public pre-verification email correction
----------------------------------------

``/register/correct-email/`` is a separate anonymous, CSRF-protected recovery
form. It remains available when new registrations are disabled and accepts a
username, the registration password and a replacement email address. It never
performs an application sign-in. Valid submissions redirect to the same
``/register/correct-email/done/`` page irrespective of account existence,
password validity, eligibility, username allowance or recipient conflict.
Form validation reports only syntax/required-field errors.

The service uses Django's password checking with timing-attack mitigation
for unknown usernames. Only active, non-staff, non-superuser accounts with
``email_verification_required=True`` and an empty ``verified_email`` are
eligible. This excludes accounts which have ever confirmed an address, even
if their current address is subsequently unverified. The corrected address
must differ from the existing address without regard to case. PostgreSQL
uniqueness constraints protect recipient addresses and known email conflicts
produce the same neutral result.

After a valid password check, a row-locked transaction changes the address,
clears any old verification state and cooldown reservation, cancels active
outbox jobs (``last_error_code='email_changed'``), and creates a new pending
verification job. On failure the entire transaction rolls back. The token
hash includes the email address, so links created for the previous address
become invalid. An already-running SMTP operation may overlap with an
address correction; a cancelled job cannot be finalised later through its
old lease, and any old link is unusable after the committed change.

PostgreSQL counters allow ten correction POSTs per client IP and five per
username per fixed UTC hour. The IP allowance is consumed before form
validation; the username allowance is consumed for syntactically valid
submissions, including unknown accounts and incorrect passwords. Username
exhaustion is neutral; IP exhaustion returns HTTP 429 with ``Retry-After``.
An unresolved client IP returns HTTP 503. Counters store only keyed HMAC
fingerprints. Verification email delivery remains asynchronous through the
existing outbox worker. Production registration is still disabled pending
separate deployment safeguards.

Authenticated password change
-----------------------------

The separate ``/profile/change-password/`` route requires a signed-in user.
It uses Django's ``PasswordChangeView`` and its standard old-password and
new-password validation, including CSRF protection. The initiating session
is preserved by Django's ``update_session_auth_hash()`` behaviour. Other
previously authenticated sessions fail their password hash check, and earlier
password-reset tokens are invalidated by the changed password hash. Queued
reset messages created before the password change are cancelled by the reset
worker if their recorded account-state signature no longer matches.
The password change validates against a locked user row and queues a security
notice to the current verified address within the same transaction. It also
invalidates outstanding email-change proposals. The separate public Password
Reset flow remains available to eligible account holders.

Authenticated email change
--------------------------

The separate ``/profile/change-email/`` route requires an authenticated
session and the current password. Five submissions per account per fixed UTC
hour are permitted. Each valid request queues confirmation to the proposed
address while preserving the current address and its verification state.
Confirmation requires the same authenticated account, a valid unexpired
24-hour token and a CSRF-protected POST. A replacement request, cancellation,
password change or account-state change invalidates the earlier proposal.
The final user-row-locked transaction enforces case-insensitive uniqueness,
updates the verified address, records an email-change timestamp, cancels
old-recipient pending deliveries and queues a notice to the former verified
address. An email change does not modify the password or session hash.
See :doc:`profile` for the full workflow and security-notice policy.

Forgotten-password recovery
---------------------------

The anonymous, CSRF-protected ``/password/reset/`` form accepts a valid email
address even while registration is disabled. Its HTTP POST handler consumes a
PostgreSQL-backed allowance of ten requests per client IP per fixed UTC hour
before validating the form; missing or untrusted client IP information returns
HTTP 503, and an exhausted IP allowance returns HTTP 429 with
``Retry-After``. Valid email submissions consume a separate allowance of
three requests per address per fixed UTC hour. Exceeding the email allowance,
an unknown address and an ineligible account all lead to the same neutral
``/password/reset/done/`` page. These controls reduce abuse but do not
establish that any given account exists.

Only active users with usable passwords are eligible. For accounts with
``email_verification_required=True``, the **current** email must be verified.
Legacy/Admin/CLI accounts with the default
``email_verification_required=False`` retain their existing policy: current
email verification is not an additional prerequisite for resetting a password.
This is a deliberate compatibility boundary; it should be revisited before
changing email-ownership requirements for existing accounts.

``accounts.password_reset.request_password_reset_email()`` uses a user row
lock to reserve a ``PasswordResetEmailJob`` without sending during the HTTP
request or disclosing account membership. It avoids duplicate active jobs
and imposes a one-minute cooldown after the previous reset request.
``PasswordResetEmailJob`` stores a recipient snapshot and keyed account-state
signature alongside retry metadata, but never a reset token, complete URL or
rendered message. A separate ``process_password_reset_queue`` worker checks
eligibility and the recorded state again, cancelling obsolete work before
creating a fresh Django reset token and multipart message. The worker shares
lease, retry and origin validation utilities with the verification worker,
but each worker processes only its own queue. The separate security worker
handles new-address confirmation and successful-change notices. Development
uses console delivery for all three queues.

The reset email links to
``/password/reset/confirm/<uidb64>/<token>/``. Django's
``PasswordResetConfirmView`` validates the token and redirects a valid GET to
a session-backed intermediate URL containing ``set-password`` rather than
the bearer token; the subsequent POST is CSRF-protected and uses Django's
configured password validators. On success the password changes and the
original token becomes invalid. The confirmation POST locks the user row and
rechecks token eligibility against the current account state. Successful
reset queues a security notice to a verified address and invalidates any
outstanding email-change proposal in the same transaction. The application
uses a Django-compatible reset-token generator that includes the last
confirmed email change when present, so returning to a previous address
cannot revive an old reset link. The completion page at
``/password/reset/complete/`` does not authenticate the user. Links also
become invalid when relevant account state changes, including a password
change; queued work is cancelled if the user's password, email or login
state changes before the worker sends it.

``never_cache`` protects the request and result views. The confirmation view
sets ``Referrer-Policy: origin``. ``aether.http`` masks the complete suffix
of reset confirmation URLs; configured plain and coloured log formatters
also redact these paths from Django/application messages. Worker logs contain
only non-sensitive error categories, job IDs and exception types. External
proxy, server and hosting access logs require their own protection; the
console backend intentionally displays the complete email only in local
worker output.

Password verification
---------------------

Password verification uses Django's standard password machinery.

Django's timing-attack mitigation is retained for unknown accounts.
Incorrect passwords and inactive users are rejected.

Both synchronous and asynchronous authentication are supported.

The backend also enforces the per-account email verification requirement
while preserving the existing neutral authentication error messages.

The backend does not explicitly log submitted credentials or passwords.
Sensitive password variables are protected in exception reports.

Brute-force protection
----------------------

Aether uses ``django-axes`` to protect authentication against repeated
failed login attempts.

``AsyncAxesStandaloneBackend`` extends django-axes'
``AxesStandaloneBackend`` and runs before the project's
``UsernameOrEmailBackend``.

It delegates asynchronous lockout checks to the original synchronous
Axes implementation through ``sync_to_async``, ensuring consistent
lockout enforcement for synchronous and asynchronous authentication.

Django's standard password verification, active-user checks, and
permission handling remain unchanged.

Lockout policy
~~~~~~~~~~~~~~

Authentication is blocked after three failed attempts for the same
account identifier and client IP address.

The lockout lasts 15 minutes. Correct credentials are also rejected
while the corresponding identifier and IP combination is locked.

Additional attempts during the lockout do not extend the cool-off period.
A successful login resets the corresponding failure counter.

Different accounts and client IP addresses maintain independent counters.

Identifier normalisation
~~~~~~~~~~~~~~~~~~~~~~~~

The ``accounts.lockouts.get_lockout_username`` function provides a
canonical account identifier for django-axes.

Known usernames and email addresses are resolved to the same
case-normalised username. Unknown identifiers are normalised without
creating or modifying user accounts.

This prevents switching between username and email to bypass the
failure threshold.

Client IP resolution
~~~~~~~~~~~~~~~~~~~~

The Axes client IP callable uses the shared
``infrastructure.request.get_client_ip`` function.

Authentication protection therefore follows the project's existing
client IP resolution policy. In production the rightmost Koyeb-added
``X-Forwarded-For`` address is required; an absent or invalid header returns
``None`` instead of using the proxy's ``REMOTE_ADDR``. Public registration
and resend reject such requests with HTTP 503. The same shared policy affects
authentication lockout and client-IP audit information.

The reverse-proxy trust assumptions are documented in :doc:`django`.

Persistence
~~~~~~~~~~~

Authentication attempts are tracked in PostgreSQL using the Axes
database handler.

The required database tables are created by the migrations provided
with django-axes. No additional accounts migrations are required for Axes
lockout tracking; separate accounts migrations manage user-model constraints.

The Axes database records are used for authentication attempt tracking and
lockout enforcement. Authentication audit events are handled separately
through the existing logging system and do not require additional database
tables.

Current lockout response
~~~~~~~~~~~~~~~~~~~~~~~~

The current implementation returns HTTP 429 when the failure limit is
reached. A custom ``AXES_LOCKOUT_CALLABLE`` returns the current remaining
time in the HTTP ``Retry-After`` header (seconds) for each blocked request,
with ``Cache-Control: no-store``. The response body contains a generic
message without revealing whether the submitted account exists.

No dedicated lockout status page or browser countdown has been implemented
yet. Visiting either login page (GET) is not itself a failed authentication
attempt; a future lockout page can use the same timing helpers to refresh
its countdown.

``accounts.lockouts.get_lockout_deadline`` determines the absolute deadline
of an active username/IP lockout from django-axes database records.
``accounts.lockouts.get_lockout_remaining_seconds`` returns the current
non-negative remaining time. A future lockout view can recalculate this value
on every request, including page refreshes, without extending the lockout.

Application login and logout
----------------------------

Aether provides its own sign-in page at ``/login/`` and a sign-out endpoint
at ``/logout/``. Both use Django's session authentication infrastructure.
The Django Admin login remains available separately at ``/admin/login/``.

``AetherLoginView`` extends Django's ``LoginView`` and uses
``AetherAuthenticationForm``. The form accepts either a username or an email
address via Django's standard ``username`` credential and displays one
neutral error message for invalid credentials. It does not implement
password verification or authentication separately from the existing backend.

Login POST requests are CSRF-protected. On success, users return to the
``home`` route by default. Django's standard safe-redirect handling
permits an internal ``next`` target while rejecting external destinations.

``AetherLoginView`` creates a one-time Django success message after
successful authentication. Invalid credentials produce neutral
validation feedback within the login form.

User-facing login/logout feedback and the Axes HTTP 429 response use
Django runtime translations. Model and form validation strings are marked
with lazy translations; standard Django authentication error translations
remain unchanged. See :doc:`../development/internationalisation`.

The sign-in page also links to ``/register/``, which accepts registration
POST only behind the development/test flag. The shared header offers
``Sign in`` and ``Sign up`` links to anonymous visitors, and ``My profile``
plus a CSRF-protected ``Sign out`` form to authenticated users. An independent
CSRF-protected language switch does not change authentication state.

``AetherLogoutView`` extends Django's ``LogoutView``, accepts POST
requests only, invalidates the session, redirects to ``home``, and
creates a one-time success message. The public home page remains
accessible without authentication.

Django Admin and the application login share the Axes failure counters,
15-minute lockouts, HTTP 429 responses, request IDs, and audit signals.
Authentication forms do not duplicate those mechanisms. Registration POST
is available only under the development/test flag. Public resend and
registration-specific IP throttling and pre-verification email correction
are implemented; dedicated lockout-status pages remain pending.


Profile and email confirmation
------------------------------

The authenticated profile at ``/profile/`` displays the current
username, email address, and ``is_email_verified`` status. Unverified users
can request a verification email through a CSRF-protected POST to
``/profile/verify-email/``. The server always uses the current account email
address rather than accepting an arbitrary recipient from the form.

The verification outbox worker uses the existing token generator and Django's
configured mailer to send both plain-text and HTML versions of the message.
A durable
``email_verification_sent_at`` timestamp in PostgreSQL enforces a 60-second
resend cooldown per account. It does not affect the verification state.

The public confirmation page at ``/email/verify/<uidb64>/<token>/`` permits
GET requests without consuming the token. A CSRF-protected POST invokes the
existing verification service and redirects to the token-free
``/email/verification-result/`` page. Confirmation responses prevent caching
and use ``Referrer-Policy: origin`` to avoid exposing the token in referrer
paths. The ``aether.http`` logger masks confirmation URL components even
when URL resolution has not completed. Configured Django application log
formatters also redact the paths; proxy and hosting logs require independent
protection.

The profile currently has no editing controls. Changing account data or
email, and production-ready public registration, remain separate work.
The registration-specific sign-in policy is already enforced by the backend.
See :doc:`profile` for the full flow and security considerations.


Authentication audit logging
----------------------------

Aether records successful login, failed login before lockout,
authenticated logout, newly triggered lockout, and subsequent blocked login
attempts. Django's ``user_logged_in``, ``user_logged_out``, and
``user_login_failed`` signals and django-axes' ``user_locked_out`` signal
are handled in ``accounts/audit.py``. Receivers are registered through
``AccountsConfig.ready()`` in ``accounts/apps.py``.

The current audit events are:

* ``authentication.login_success`` (``INFO``);
* ``authentication.logout`` (``INFO``);
* ``authentication.login_failed`` (``INFO``);
* ``authentication.lockout`` (``WARNING``);
* ``authentication.lockout_denied`` (``WARNING``).

All authentication audit events include ``identifier_hash`` and
``client_ip``. Successful login and authenticated logout events also
include ``user_id``, identifying the verified authenticated user.

Failed login and lockout events do not contain ``user_id``, even when
the submitted identifier corresponds to an existing account. A claimed
account identity must not be confused with an authenticated user.

The identifier fingerprint is calculated from the canonical username
using a keyed SHA-256 HMAC. Known usernames and email addresses belonging
to the same account produce the same fingerprint.

New lockout events additionally include the failure count, configured
cool-off duration, remaining-time snapshot, and UTC deadline. The
deadline is formatted with second-level precision. Repeated blocked
attempts include an updated remaining-time snapshot.

Request IDs are assigned independently of account identifiers and included
in request-scoped server logs through the shared logging filter. They connect
messages from the same HTTP request but are not evidence of authenticated
identity. See :doc:`../development/logging` for request correlation.

Custom authentication audit events do not expose plaintext usernames,
email addresses, passwords, or submitted credentials.

Repeated blocked attempts do not extend the lockout or produce additional
``authentication.lockout`` events. Each blocked authentication POST instead
produces ``authentication.lockout_denied`` with a recalculated remaining-time
snapshot; GET requests do not create such events. django-axes
continues to manage failed-attempt records and enforcement in PostgreSQL,
with its standard sensitive-parameter masking unchanged.

The audit receivers also cover Django Admin and can be reused by future
application-specific views that use Django's authentication mechanisms.

See :doc:`../development/logging` for the log format, destinations, and
sensitive-data handling.


Authorisation
-------------

Authentication and authorisation are separate responsibilities.

The backend inherits Django's standard group and permission behaviour
from ``ModelBackend``.

Aether does not currently define application-specific roles or access
policies. Those rules will be introduced alongside the features they
protect.

The ``is_staff`` flag controls eligibility for Django administration,
not an application-specific access level.

Implementation scope
--------------------

The current implementation provides validated email requirements for account
creation, username-or-email authentication, application login and logout,
profile security actions, verified email replacement, password security
notifications and user-requested email verification, together with
brute-force protection through django-axes. Django Admin and the application
use the same protected authentication flow. Registration POST is gated to
development and tests; recovery requests and verification/resend views are
available independently. Production email delivery requires deployed workers
and validated SMTP settings. Enabling public production registration,
production hardening, username editing and a dedicated
lockout-status page remain outside the current scope.
