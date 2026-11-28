Project structure
=================

Aether is still at an early stage, so the repository is intentionally small.
The current structure contains the Django project configuration, local
development infrastructure, automated tests, documentation, and code-quality
tooling.

Application-specific Django apps, integrations, and service layers are added as
the corresponding functionality is implemented rather than being created in
advance.

The ``accounts`` application manages user accounts and authentication, while
the ``core`` application provides the initial public home page.

Tests that belong to application components are introduced together with the
code they verify.

Current structure
-----------------

The repository currently has the following top-level structure:

.. code-block:: text

   aether-app/
   ├── .github/
   │   └── workflows/
   │       └── code-quality.yml
   ├── accounts/
   │   ├── management/
   │   │   ├── __init__.py
   │   │   └── commands/
   │   │       ├── __init__.py
   │   │       ├── _email_queue_common.py
   │   │       ├── process_password_reset_queue.py
   │   │       ├── process_security_email_queue.py
   │   │       ├── prune_public_request_counters.py
   │   │       └── process_verification_email_queue.py
   │   ├── migrations/
   │   │   ├── __init__.py
   │   │   ├── 0001_initial.py
   │   │   └── ...
   │   ├── tests/
   │   │   ├── __init__.py
   │   │   ├── registration_helpers.py
   │   │   ├── test_account_security.py
   │   │   ├── test_admin.py
   │   │   ├── test_audit.py
   │   │   ├── test_backends.py
   │   │   ├── test_commands.py
   │   │   ├── test_email_outbox.py
   │   │   ├── test_email_worker.py
   │   │   ├── test_email_worker_command.py
   │   │   ├── test_email_verification.py
   │   │   ├── test_forms.py
   │   │   ├── test_interface_translations.py
   │   │   ├── test_lockout_responses.py
   │   │   ├── test_lockouts.py
   │   │   ├── test_login_ui.py
   │   │   ├── test_managers.py
   │   │   ├── test_models.py
   │   │   ├── test_password_change.py
   │   │   ├── test_password_reset.py
   │   │   ├── test_password_reset_worker.py
   │   │   ├── test_profile_verification.py
   │   │   ├── test_public_rate_limits.py
   │   │   ├── test_public_resend.py
   │   │   ├── test_public_email_correction.py
   │   │   ├── test_public_request_counter_cleanup.py
   │   │   ├── test_registration_flow.py
   │   │   ├── test_registration_form.py
   │   │   ├── test_registration_page.py
   │   │   ├── test_registration_service.py
   │   │   ├── test_registration_throttle.py
   │   │   ├── test_validators.py
   │   │   └── test_views.py
   │   ├── templates/
   │   │   └── accounts/
   │   │       ├── email/
   │   │       │   ├── password_reset.html
   │   │       │   ├── password_reset.txt
   │   │       │   ├── security.html
   │   │       │   ├── security.txt
   │   │       │   ├── verification.html
   │   │       │   └── verification.txt
   │   │       ├── email_change.html
   │   │       ├── email_change_confirm.html
   │   │       ├── email_verification_confirm.html
   │   │       ├── email_verification_result.html
   │   │       ├── login.html
   │   │       ├── password_change.html
   │   │       ├── password_reset_complete.html
   │   │       ├── password_reset_confirm.html
   │   │       ├── password_reset_done.html
   │   │       ├── password_reset_request.html
   │   │       ├── register.html
   │   │       ├── registration_check_email.html
   │   │       ├── registration_resend_email.html
   │   │       ├── registration_resend_done.html
   │   │       ├── registration_correct_email.html
   │   │       ├── registration_correct_email_done.html
   │   │       └── profile.html
   │   ├── __init__.py
   │   ├── account_security.py
   │   ├── admin.py
   │   ├── apps.py
   │   ├── audit.py
   │   ├── backends.py
   │   ├── email_change_views.py
   │   ├── email_outbox.py
   │   ├── email_worker.py
   │   ├── email_verification.py
   │   ├── password_reset.py
   │   ├── password_reset_worker.py
   │   ├── public_recovery.py
   │   ├── emails.py
   │   ├── forms.py
   │   ├── lockout_responses.py
   │   ├── lockouts.py
   │   ├── managers.py
   │   ├── models.py
   │   ├── public_rate_limits.py
   │   ├── registration.py
   │   ├── security_email_worker.py
   │   ├── security_emails.py
   │   ├── tokens.py
   │   ├── urls.py
   │   ├── validators.py
   │   └── views.py
   ├── config/
   │   ├── __init__.py
   │   ├── asgi.py
   │   ├── logging.py
   │   ├── settings.py
   │   ├── urls.py
   │   └── wsgi.py
   ├── core/
   │   ├── migrations/
   │   │   └── __init__.py
   │   ├── templates/
   │   │   └── core/
   │   │       └── home.html
   │   ├── tests/
   │   │   ├── __init__.py
   │   │   └── test_views.py
   │   ├── __init__.py
   │   ├── admin.py
   │   ├── apps.py
   │   ├── models.py
   │   ├── urls.py
   │   └── views.py
   ├── locale/
   │   ├── .gitkeep
   │   ├── uk/
   │   │   └── LC_MESSAGES/
   │   │       └── django.po
   │   └── pl/
   │       └── LC_MESSAGES/
   │           └── django.po
   ├── docs/
   │   ├── source/
   │   │   ├── architecture/
   │   │   ├── deployment/
   │   │   ├── development/
   │   │   ├── getting-started/
   │   │   ├── integrations/
   │   │   ├── reference/
   │   │   ├── security/
   │   │   ├── conf.py
   │   │   └── index.rst
   │   ├── Makefile
   │   ├── make.bat
   │   └── README.md
   ├── infrastructure/
   │   ├── __init__.py
   │   ├── log_redaction.py
   │   ├── request.py
   │   └── request_id.py
   ├── static/
   │   ├── css/
   │   │   ├── foundations/
   │   │   │   └── tokens.css
   │   │   ├── components/
   │   │   │   ├── alert.css
   │   │   │   ├── button.css
   │   │   │   ├── form-field.css
   │   │   │   └── header.css
   │   │   ├── pages/
   │   │   │   ├── email-verification.css
   │   │   │   ├── home.css
   │   │   │   ├── login.css
   │   │   │   ├── register.css
   │   │   │   └── profile.css
   │   │   ├── base.css
   │   │   └── layout.css
   │   ├── favicons/
   │   ├── images/
   │   │   ├── aether_logo.png
   │   │   └── aether_logo_full.png
   │   └── js/
   │       └── language-switch.js
   ├── templates/
   │   ├── components/
   │   │   ├── form_field.html
   │   │   └── messages.html
   │   ├── includes/
   │   │   └── header.html
   │   └── base.html
   ├── tests/
   │   ├── __init__.py
   │   ├── test_authentication_settings.py
   │   ├── test_database.py
   │   ├── test_django_entrypoints.py
   │   ├── test_frontend.py
   │   ├── test_language_switch.py
   │   ├── test_logging.py
   │   ├── test_messages.py
   │   ├── test_password_reset_logging.py
   │   ├── test_request.py
   │   ├── test_request_id.py
   │   ├── settings_helpers.py
   │   ├── test_settings.py
   │   ├── test_settings_i18n.py
   │   ├── test_settings_database.py
   │   ├── test_settings_email.py
   │   ├── test_settings_registration.py
   │   ├── test_settings_security.py
   │   └── test_template_translations.py
   ├── .env.example
   ├── .gitignore
   ├── .python-version
   ├── compose.yaml
   ├── LICENSE
   ├── manage.py
   ├── pyproject.toml
   ├── README.md
   └── uv.lock


Accounts application
--------------------

``accounts/``
~~~~~~~~~~~~~

The ``accounts`` package contains Aether's project-specific user-account
functionality.

The application currently defines a custom Django user model based on
``AbstractUser``. Keeping a project-owned user model from the beginning allows
account-specific fields and authentication behaviour to evolve without
replacing Django's built-in user model later.

The current user model retains ``username`` as Django's primary user identifier.
Usernames are limited to 3--32 ASCII characters and may contain letters,
digits, periods, underscores, and hyphens. They must start and end with a
letter or digit.

Username and email uniqueness are both enforced case-insensitively at the
database level while their stored values are not forcibly converted entirely
to lowercase. Every account requires a non-blank email address. Account creation
through the custom user manager additionally validates email syntax and length
using Django's ``EmailField``.

The authentication backend accepts either a username or an email address,
with case-insensitive matching. It inherits Django's standard password
hash verification, active-user checks, and group/permission handling. An
additional per-account verification requirement protects future public
registrations without altering access for existing Admin/CLI accounts.

Django groups and permissions remain available through ``AbstractUser`` and
will be used when application access rules are introduced. No project-specific
roles or access levels are defined at this stage.

``accounts/models.py``
~~~~~~~~~~~~~~~~~~~~~~

Defines the project-specific ``User`` model and the database constraints that
protect account identifiers.

The model retains ``username`` as Django's ``USERNAME_FIELD`` while enforcing
the project-specific username length and syntax rules. Functional unique
constraints prevent usernames and email addresses that differ only by letter
case from representing separate accounts. A PostgreSQL check constraint rejects
empty and whitespace-only email addresses, including direct ORM writes that
bypass the custom user manager.

The model also stores the most recently verified email address in the
non-editable ``verified_email`` field. The ``is_email_verified`` property
compares that address with the current email without changing account
activation or authentication permissions. New accounts are unverified.

The non-editable ``email_verification_required`` flag defaults to ``False``
and controls whether a verified current email is necessary for sign-in.
It is separate from ownership verification and Django's ``is_active`` flag.

The non-editable ``email_verification_sent_at`` field records the last
verification email request for a PostgreSQL-backed delivery cooldown. It does
not represent ownership verification and is not an account-activation flag.

The separate ``PublicRequestCounter`` model stores keyed rate-limit counters
and expiry timestamps. It does not store plaintext IP addresses, usernames or
email addresses and is not registered in Django Admin.

The ``VerificationEmailJob`` model stores pending verification delivery jobs,
a snapshot of the intended recipient, retry and lease metadata, and a partial
PostgreSQL uniqueness constraint for active jobs. It stores neither rendered
messages nor verification tokens and is not registered in Django Admin.

The separate ``PasswordResetEmailJob`` model stores password-reset delivery
jobs with a recipient snapshot and keyed account-state signature, retry and
lease metadata, and its own active-job uniqueness constraint. Neither reset
tokens nor rendered messages are stored in the outbox. The separate
``SecurityEmailJob`` model represents a proposed email change or an
informational security event, including the recipient snapshot, request
language, state signature and delivery metadata. A confirmation has a
24-hour lifetime and explicit invalidation state. The user model records
``email_changed_at`` after successful confirmation.

``accounts/email_outbox.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides an atomic queue-reservation service for verification messages.
It checks current verification state, active jobs and the existing per-account
one-minute request interval. Enqueuing does not perform SMTP I/O. Registration
and authenticated profile views use this service; the separate worker sends
the queued messages.

``accounts/email_worker.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Claims eligible outbox rows with PostgreSQL ``SKIP LOCKED`` and a five-minute
lease. Delivery runs outside the claim transaction, uses a trusted explicit
public origin and the existing plain-text/HTML templates, and checks
account activation, the recipient snapshot and verification state before
sending. Transport errors and unexpected message preparation or delivery
errors have bounded backoff and terminal states. Only stable error categories
are persisted; logs exclude exception details and verification URLs. A
previous worker cannot update a job reclaimed under a newer lease. As with other SMTP
workers, delivery is at least once, not exactly once.

``accounts/management/commands/process_verification_email_queue.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Runs the independent verification email worker. ``--once`` processes at most
one job; the normal mode polls continuously. Unexpected infrastructure
errors fail the one-shot mode, but the continuous mode logs only the exception
type, pauses and retries polling. ``--public-origin`` is mandatory, and a
production worker refuses HTTP origins. It does not run automatically
alongside Django's development server.

``accounts/password_reset.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides the privacy-preserving service that decides account eligibility and
atomically reserves a password-reset email job, with active-job deduplication,
a one-minute request cooldown, and an HMAC signature of relevant account state.
It does not perform delivery or sign the requester in.

``accounts/password_reset_worker.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Claims and delivers password-reset jobs using the shared lease and retry
helpers in ``accounts.email_worker``. It cancels jobs for missing, inactive,
ineligible or changed accounts, creates the token only at delivery time, and
uses multipart email templates. The worker never stores tokens or URLs.

``accounts/management/commands/_email_queue_common.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines ``EmailQueueMixin``, shared by the three concrete worker management
commands. It validates polling parameters and the trusted public origin,
closes stale database connections, and handles ``--once`` and continuous
polling errors. The mixin does not subclass ``BaseCommand``; concrete
commands do and implement ``handle()``.

``accounts/management/commands/process_password_reset_queue.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Runs the independent password-reset queue worker. Like verification delivery,
it requires a trusted ``--public-origin`` and supports ``--once`` and
continuous operation; it does not process verification messages.

``accounts/account_security.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Implements the transactional request, confirmation and cancellation of a
proposed address, a state-bound confirmation token and queued notifications.
It preserves the current address until confirmed and invalidates old links
and deliveries at the appropriate account-state boundary.

``accounts/email_change_views.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides the protected request and cancellation routes and a confirmation
view requiring the requesting account. It rate-limits password attempts,
uses CSRF and no-store responses, and avoids exposing a confirmation token
in the login redirect.

``accounts/security_emails.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Builds localised multipart confirmation and security-notice messages under
the saved translation context. Only confirmation messages contain a token.

``accounts/security_email_worker.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Claims security jobs with the existing lease and retry infrastructure,
rejects stale proposals, renders messages, and finalises the original lease
without holding a database lock across SMTP.

``accounts/management/commands/process_security_email_queue.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Runs the independent security email worker using ``EmailQueueMixin`` and a
trusted public origin.

``accounts/public_recovery.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Implements public resend for unverified registration accounts. It locks the
account before checking the submitted email and calling the outbox service.
Unknown, verified and ineligible accounts do not produce a delivery job.
The same module handles credential-checked correction of a never-verified
registration address. It serialises changes with a user row lock, cancels
active old-recipient jobs and queues a new job atomically; email uniqueness
collisions and ineligible users produce neutral outcomes.

``accounts/public_rate_limits.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides atomic, fixed-window PostgreSQL request accounting for registration,
verification-email resend, password recovery and correction of an unverified
email address. Independent action and identity keys are protected using Django's keyed HMAC.
Registration POST consumes an IP allowance. Public resend consumes IP and
email allowances. Pre-verification correction consumes separate IP and
username allowances. Authenticated email change consumes a separate user
allowance before current-password validation. The module also calculates the remaining time until
the next fixed UTC window for HTTP ``Retry-After`` responses.

``accounts/management/commands/prune_public_request_counters.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines a Django management command that deletes expired request counters in
batches, with a dry-run option. It is not yet scheduled in production.

``accounts/managers.py``
~~~~~~~~~~~~~~~~~~~~~~~~

Defines ``AetherUserManager``, extending Django's ``UserManager``. The
``User`` model exposes it through ``objects``. The manager requires an email
address and applies Django email-field validation when creating users and
superusers through synchronous and asynchronous methods. It preserves Django's
standard account creation and email-domain normalisation behaviour.

The manager does not automatically validate arbitrary ``save()`` operations,
``QuerySet.create()``, or ``QuerySet.update()`` calls. Form validation and
database constraints remain separate enforcement layers.

``accounts/tokens.py``
~~~~~~~~~~~~~~~~~~~~~~

Defines the email verification token generator using Django's standard
password-reset token infrastructure. Tokens are bound to the account,
its current email address, and verification state. The application password
reset generator preserves Django's token contract for unchanged accounts
and incorporates the most recent confirmed email change when present.

``accounts/email_verification.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides the transaction-safe server-side email verification service.
It validates tokens and persists the verified address without changing
account activation or permissions. Its
``locked_unverified_email_user()`` helper locks the user row inside the
caller's transaction and is used by the outbox reservation service.

``accounts/emails.py``
~~~~~~~~~~~~~~~~~~~~~~

Provides both verification and password-reset token/path builders and
plain-text/HTML multipart email message builders. The corresponding outbox
workers use these helpers and send messages through Django's configured mailer. This module no longer has a
synchronous HTTP delivery service.

``accounts/backends.py``
~~~~~~~~~~~~~~~~~~~~~~~~

Defines ``UsernameOrEmailBackend``, a subclass of Django's
``ModelBackend``.

The backend selects the username or email lookup according to the
presence of ``@`` in the submitted identifier. Both lookups are
case-insensitive.

Synchronous and asynchronous authentication use Django's password
verification and timing-attack mitigation mechanisms. The backend
preserves Django's inactive-user checks and permission system and adds
``user_can_authenticate()`` enforcement for accounts that explicitly
require verified email to sign in.

The module also defines ``AsyncAxesStandaloneBackend``, which provides
asynchronous compatibility for the django-axes lockout checks.

``accounts/lockouts.py``
~~~~~~~~~~~~~~~~~~~~~~~~

Provides the account identifier normalisation function used by django-axes.

Known usernames and email addresses are resolved to the same
case-normalised username. Unknown identifiers are normalised without
creating or modifying user accounts.

This enables a shared failure counter for both authentication identifiers
of the same account.

The module also provides ``get_lockout_deadline`` and
``get_lockout_remaining_seconds``. These helpers use the django-axes database
records, resolved client IP address, and configured cool-off period to
calculate the deadline of an active lockout and the remaining seconds.
They support audit reporting and future authentication interfaces without
reading log messages.

``accounts/validators.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines reusable validation rules for account identifiers.

The current username validator accepts 3--32 ASCII characters using letters,
digits, periods, underscores, and hyphens, with an alphanumeric first and last
character.

``accounts/admin.py``
~~~~~~~~~~~~~~~~~~~~~

Registers the custom user model with Django administration and extends the
standard user administration configuration so the required email address is
available when accounts are created. The additional fieldset uses Django's
translation machinery and the standard ``Personal info`` label.

``accounts/apps.py``
~~~~~~~~~~~~~~~~~~~~

Defines the Django application configuration for the accounts package.

The ``ready()`` method registers the authentication audit signal receivers
during application initialisation.

``accounts/audit.py``
~~~~~~~~~~~~~~~~~~~~~

Defines Django signal receivers for successful login, failed login,
authenticated logout, and newly triggered authentication lockouts.

The receivers write structured messages to ``aether.audit``. All events
include a keyed SHA-256 HMAC fingerprint of the canonical login identifier
and the resolved client IP address. Successful login and authenticated
logout events also include the verified ``user_id``.

Failed authentication and lockout events do not include a user ID.
New lockout events additionally record the failure count, configured
duration, remaining-time snapshot, and UTC deadline.

Plaintext usernames, email addresses, and credentials are excluded from
custom authentication audit events. Anonymous logout signals are ignored.
Repeated blocked POST requests are audited separately through
``accounts/lockout_responses.py``.

``accounts/lockout_responses.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Implements the response callable used by django-axes for HTTP 429. It provides
an up-to-date ``Retry-After`` header and prevents caching. It records a
``authentication.lockout_denied`` audit event for repeated blocked POSTs,
without creating an additional database model or extending the deadline.

``accounts/forms.py``
~~~~~~~~~~~~~~~~~~~~~

Defines ``AetherAuthenticationForm``, extending Django's standard
``AuthenticationForm`` with a username-or-email label and neutral errors.
``AetherPasswordResetRequestForm`` provides a translatable email-only request
form for password recovery.
``AetherRegistrationForm`` extends Django's ``UserCreationForm`` to validate
username, email, and matching passwords through the standard model and
password validators. The form checks email uniqueness case-insensitively
and sets the email-verification-required policy before saving.
``AetherEmailCorrectionForm`` validates syntax for the username, existing
password field and corrected email without looking up account membership.

``accounts/registration.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Creates public-registration accounts and their verification-email jobs in
one transaction using the validated form and outbox service. On PostgreSQL
uniqueness races, maps known constraint names to field-specific
``ValidationError`` results without hiding unrelated integrity errors.
A failed job reservation rolls back account creation. No SMTP runs here.

``accounts/views.py``
~~~~~~~~~~~~~~~~~~~~~

Defines ``AetherLoginView`` and ``AetherLogoutView``, extending Django's
standard session login and logout views.

The login view uses ``AetherAuthenticationForm`` and the application login
template. Both views create one-time success messages after successful
sign-in or sign-out.

``AetherRegistrationView`` displays the registration form on GET and
redirects authenticated visitors to the profile. With
``REGISTRATION_ENABLED=False``, POST returns HTTP 405. With the flag enabled
in development or tests, POST validates the form and calls
``create_registration_user()`` to save an unverified account together with its
outbox job. Recognised uniqueness conflicts appear beside the relevant form
field; job creation failures roll back the account. The token-free
``RegistrationCheckEmailView`` reports queuing, not confirmed delivery.
Registration POST is rate-limited before form validation using the shared
client IP resolver; denied requests return HTTP 429, or 503 if the address
cannot be determined. Production rejects an enabled registration flag.
``AetherEmailCorrectionView`` enforces separate IP and username limits,
then invokes the transactional correction service without signing in. Its
neutral result page never discloses account existence or the submitted data.
The password-reset request view enforces IP/email limits, validates its form,
queues eligible accounts and redirects to a neutral result. The confirmation
view uses Django's reset token and password form, while the completion view
returns to sign-in without creating a session. The authenticated
``AetherPasswordChangeView`` uses Django's current-password validation and
preserves the initiating session after changing the password. Both password
views validate under the user-row lock and enqueue a notice on success for
verified recipients, while invalidating pending address-change proposals.

``ProfileView`` displays read-only account details, pending email change and
links to separate email/password actions; its responses prevent caching.
``RequestEmailVerificationView`` enqueues CSRF-protected profile verification
requests and reports queued, already queued, cooldown or verified states.
``EmailVerificationConfirmView`` provides a public confirmation page on GET
and invokes the verification service only on POST.
``EmailVerificationResultView`` displays a token-free result page.

``accounts/urls.py``
~~~~~~~~~~~~~~~~~~~~

Registers application login at ``/login/``, staged registration at
``/register/``, the token-free ``/register/check-email/`` result page,
public resend at ``/register/resend/`` and its neutral result page at
``/register/resend/done/``, email correction at
``/register/correct-email/`` and its neutral result at
``/register/correct-email/done/``, password reset at
``/password/reset/`` with ``/password/reset/done/`` and
``/password/reset/confirm/<uidb64>/<token>/``, the completion page at
``/password/reset/complete/``, and POST-only logout at ``/logout/``. It also
exposes the authenticated profile at ``/profile/`` and password change at
``/profile/change-password/``, the email change request at
``/profile/change-email/``, its POST-only cancellation route at
``/profile/change-email/cancel/`` and confirmation route at
``/email/change/confirm/<job_id>/<token>/``, the POST-only email request at
``/profile/verify-email/``, the public
confirmation page at ``/email/verify/<uidb64>/<token>/``, and the token-free
result page at ``/email/verification-result/``. Django Admin authentication
remains independent.

``accounts/templates/accounts/login.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides the sign-in form, Django CSRF token, neutral validation messages,
and a safe ``next`` field. It extends the shared Aether base template and
links to password recovery, registration, public resend and email correction.

``accounts/templates/accounts/password_change.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides the authenticated, CSRF-protected current-password and new-password
form using the shared registration styles. Success returns to the profile.

``accounts/templates/accounts/password_reset_*.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Four public pages handle request, neutral result, Django password-reset
confirmation and completion. They reuse shared form markup and the
registration stylesheet. A successful reset does not authenticate the user.

``accounts/templates/accounts/register.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Displays the registration form and standard Django password guidance. Its
submit button is disabled unless the development/test registration flag is
enabled. Invalid POST submissions render field errors without revealing the
password values.

``accounts/templates/accounts/registration_check_email.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Displays a token-free registration result with guidance on email confirmation
and links to the public resend and correction forms. It never includes the
recipient address in the page URL.

``accounts/templates/accounts/registration_resend_email.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides the public email-only resend form and its CSRF token without
revealing whether the submitted address belongs to an account.

``accounts/templates/accounts/registration_resend_done.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Displays the same token-free outcome for unknown, verified, rate-limited
and eligible addresses. It never repeats the submitted email.

``accounts/templates/accounts/registration_correct_email.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides an anonymous, CSRF-protected username, password and corrected email
form using the existing registration stylesheet and translated labels.

``accounts/templates/accounts/registration_correct_email_done.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Shows the same token-free result for successful, unknown, incorrect-password,
username-throttled and otherwise ineligible requests.

``accounts/templates/accounts/profile.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Displays the current username, email address, and verification status without
inline editing. Separate account actions link to the email/password change
forms. A pending proposal can be cancelled through a CSRF-protected POST.
Unverified users can request verification through a separate POST form.

``accounts/templates/accounts/email/``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Contains plain-text and HTML templates for verification, password-reset and
security email messages rendered by their respective workers.

``accounts/templates/accounts/email_change.html`` and ``email_change_confirm.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provide the new-address and current-password form and the matching-account
confirmation form. Both use the shared account form styles; confirmation
GET does not change the address.

``accounts/templates/accounts/email_verification_confirm.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Displays the confirmation form on GET without changing verification state.
The confirmation is submitted via POST with a CSRF token.

``accounts/templates/accounts/email_verification_result.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Displays the result after confirmation at a URL that contains no token.

``accounts/migrations/``
~~~~~~~~~~~~~~~~~~~~~~~~

Contains database migrations for the accounts application. The custom user
model is introduced in ``0001_initial.py``, while later migrations evolve the
account identifier rules, database constraints, email verification state, and
verification-message cooldown. Later migrations add request counters, the verification email outbox and the
password-reset email outbox (``0009_passwordresetemailjob.py``). The next
schema change adds the security outbox and email-change timestamp. Migration
files are generated with Django's ``makemigrations`` command.

``accounts/tests/``
~~~~~~~~~~~~~~~~~~~

Contains automated tests specific to the accounts application, including:

* user model behaviour and database constraints, including non-blank email;
* synchronous and asynchronous user-manager email validation;
* Django administration integration, including required email and form
  validation on creation;
* ``createsuperuser`` command integration, including required email and
  successful non-interactive account creation;
* account identifier validation and case-insensitive uniqueness;
* username-or-email authentication with case-insensitive lookups;
* password verification, inactive-user rejection, and timing-attack mitigation;
* synchronous and asynchronous authentication;
* inherited Django group and permission handling;
* authentication lockout thresholds and identifier normalisation;
* lockout expiration, counter resets, and account/IP isolation;
* asynchronous lockout enforcement;
* lockout deadline calculation, remaining time, and expiry;
* successful and failed login, logout, and lockout audit events, including
  sensitive-data handling and separate repeat-denial events;
* HTTP 429 response headers and recalculated lockout wait times;
* application login form, CSRF, safe redirects, and POST-only logout;
* verification email outbox reservations and transactional rollback;
* worker lease recovery, bounded retries, unexpected preparation and backend
  errors, safe exception logging, stale-recipient cancellation,
  public-origin validation and continuous worker error recovery;
* password-reset neutral responses, request limits, eligibility, token
  confirmation and invalidation, independent delivery and shared worker
  commands, with reset URL masking at the logging boundary;
* persistent public rate-limit counters and concurrent request accounting;
* staged registration POST throttling, response headers and failure-closed
  handling of unresolved client IP addresses;
* expired public counter maintenance through a Django management command;
* registration GET, disabled-by-default and gated POST, form errors,
  CSRF validation, atomic job creation and rollback, token-free result,
  and authenticated redirect;
* end-to-end registration, email confirmation and subsequent sign-in;
* profile access, read-only account details, and email verification status;
* verified email changes, expiry, cancellation, ownership and conflicts;
* security notification jobs, language selection and delivery failure handling;
* profile email queue requests, recipient selection, resend cooldown, and
  worker-driven delivery failure retries;
* public token confirmation, CSRF-protected POST, token invalidation, and
  token redaction from application HTTP logs;
* shared session, Axes, and audit behaviour across Admin and application;
* translation hooks for account labels, validation text, login/logout feedback,
  and lockout responses.


Core application
----------------

``core/``
~~~~~~~~~

The ``core`` application provides general-purpose pages that do not belong to
a specific application domain.

The current implementation exposes a public home page at ``/``. The page
displays the full Aether logo within the shared application layout.

The header links the compact Aether brand to the home page and offers
``Sign in`` and ``Sign up`` to anonymous users. Authenticated users see
``My profile`` and the POST-only ``Sign out`` control. The language selector
is available in either state; the header is fixed on desktop and sticky on
mobile.
A sidebar and additional navigation menus are not implemented.

``core/apps.py``
~~~~~~~~~~~~~~~~

Defines the Django application configuration through ``CoreConfig``.

``core/views.py``
~~~~~~~~~~~~~~~~~

Defines the ``home`` view, which renders the public home page.

``core/urls.py``
~~~~~~~~~~~~~~~~

Defines the ``home`` URL pattern for the root path ``/``.

``core/templates/core/home.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines the home page template, which extends the shared base layout,
loads its own stylesheet, displays the full Aether logo as the page heading,
and marks the page title for translation.

``core/admin.py``
~~~~~~~~~~~~~~~~~

Reserved for future Django administration registrations.

``core/models.py``
~~~~~~~~~~~~~~~~~~

Reserved for future core application models. No database models are currently
defined by this application.

``core/migrations/``
~~~~~~~~~~~~~~~~~~~~~

Contains the Django migrations package. No core database migrations are
currently required.

``core/tests/``
~~~~~~~~~~~~~~~

Contains application-specific tests for home page routing, anonymous
access, template inheritance, the header's home link, and discovery of
stylesheets, logos, and favicon assets.


Shared interface resources
--------------------------

``templates/base.html``
~~~~~~~~~~~~~~~~~~~~~~~

Defines the shared HTML document, favicon links, and stylesheet load order.
Shared stylesheets load before the page-specific ``page_styles`` block.

The ``lang`` attribute follows Django's active translation language rather
than a fixed English value. The template includes the fixed site header on
every page, renders one-time Django messages, and provides the main content
block.

``templates/includes/header.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides the common site header and session-aware account navigation. The
``Sign in`` and ``Sign up`` links for anonymous users, authenticated
``My profile`` link, and POST-only ``Sign out`` button reuse the shared
button styles. The registration link remains visible when the registration
gate is disabled; its destination retains the disabled form and HTTP POST
restrictions. User-visible navigation and accessibility labels use Django
template translation tags.

``templates/components/form_field.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides reusable Django form-field labels, widgets, help text and
validation errors. Help and error IDs match Django's built-in ARIA references.
Application templates include this partial rather than repeating its markup.

``templates/components/messages.html``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Renders one-time Django notifications using the shared semantic alert
component. The notification region has a translatable accessibility label.
Messages are displayed before the page-specific content.

``static/css/foundations/tokens.css``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Contains the light-only primitive and semantic colour palette, spacing,
typography, control sizing and the mobile-first responsive viewport rules.

``static/css/base.css``
~~~~~~~~~~~~~~~~~~~~~~~

Contains document defaults, box sizing and common keyboard focus indicators.

``static/css/layout.css``
~~~~~~~~~~~~~~~~~~~~~~~~~

Controls shared maximum content width and responsive page gutters.

``static/css/components/alert.css``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines shared success, error, warning, and informational alerts,
including compact validation feedback for authentication forms.

``static/css/components/button.css``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines reusable primary and quiet button variants, including links styled
as buttons.

``static/css/components/form-field.css``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines shared label, widget, help-text and validation styles used by Django
forms.

``static/css/components/header.css``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines the header branding, language selector and mobile wrapping layout.

``static/css/pages/home.css``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Centres the Aether logo in the available home page content area.

``static/css/pages/login.css``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines the login-page layout, branding, title, panel, form spacing,
and submit button width. Shared components provide the form controls,
buttons, and validation feedback.

``static/css/pages/register.css``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines the compact staged registration and check-email layouts using
existing Aether design tokens and shared field components.

``static/css/pages/profile.css``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines account profile layout, verification status styling and responsive
security actions and pending-address presentation.

``static/css/pages/email-verification.css``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines the confirmation form and token-free result page layouts.

``static/js/language-switch.js``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Submits the header language-selection form when its selected value changes.
The form retains Django's CSRF protection and a no-JavaScript fallback.

For the component and viewport rules, see :doc:`../development/frontend`.

``static/images/``
~~~~~~~~~~~~~~~~~~~

Contains ``aether_logo.png``, used in the shared header and login page,
and ``aether_logo_full.png``, displayed on the home page.

``static/favicons/``
~~~~~~~~~~~~~~~~~~~~

Contains browser favicons, the Apple touch icon, and the web application
manifest. These assets are referenced from the shared base template.

The interface currently loads Inter through Google Fonts. It has no footer or
responsive sidebar layout implementation at this stage.


Django project configuration
----------------------------

``config/``
~~~~~~~~~~~

The ``config`` package contains the project-level Django configuration.

It is responsible for settings, root URL routing, and the WSGI and ASGI
application entry points. Application-specific code should not normally be
placed here.

``config/settings.py``
~~~~~~~~~~~~~~~~~~~~~~

The main Django settings module.

The file currently handles:

* environment-variable loading;
* explicit runtime environment classification;
* validation of required and production-sensitive configuration;
* a default-off registration feature gate that cannot be enabled in
  production pending the remaining deployment and abuse safeguards;
* Django security settings;
* environment-specific client IP resolution and proxy policy;
* installed applications and middleware;
* the project-specific Django user model;
* authentication lockout protection through django-axes;
* PostgreSQL configuration;
* database connection settings;
* logging level selection and logging configuration integration;
* password validation;
* internationalisation;
* shared template discovery and static file configuration;
* email backend configuration.

Configuration is environment-driven. Local development values are loaded from
``.env``, while deployment environments can provide their own environment
variables.

Email configuration follows the same boundary. Development and test
environments use Django's console backend, while production uses a
provider-neutral SMTP configuration. Mailjet-specific details are kept in
:doc:`../integrations/mailjet`.

Database URLs are validated before being converted into Django database
settings. Aether currently requires PostgreSQL rather than supporting multiple
database backends.

For a detailed explanation of the configuration model, see
:doc:`configuration`.

For the complete environment-variable reference, see
:doc:`../reference/environment-variables`.

``config/logging.py``
~~~~~~~~~~~~~~~~~~~~~

Contains the project logging configuration.

The module is responsible for:

* validating configured log levels;
* defining plain and coloured formatters;
* configuring console logging;
* configuring rotating development log files;
* separating development and production handlers;
* defining the ``aether``, Django, database, and audit logger groups;
* attaching request correlation IDs to log records through a shared
  logging filter.

Development console output uses ``colorlog``. Local development also writes
plain-text logs to ``logs/aether.log`` with rotation.

Production does not configure a file handler and writes logs only to the
console.

See :doc:`../development/logging` for the detailed logging policy.

``config/urls.py``
~~~~~~~~~~~~~~~~~~

Defines the root URL configuration for the Django project.

The root URL configuration exposes the Django administration interface at
``/admin/`` and includes the ``core`` application routes at ``/``.

The root URL configuration includes application routes for authentication,
the profile, email verification and authenticated security changes. Additional routes will be
introduced alongside their functionality.

``config/asgi.py``
~~~~~~~~~~~~~~~~~~

Exposes the ASGI application used by ASGI-compatible application servers.

Keeping the ASGI entry point available allows the deployment architecture to
support asynchronous Django capabilities if they are required later.

``config/wsgi.py``
~~~~~~~~~~~~~~~~~~

Exposes the WSGI application used by WSGI-compatible application servers.

The final production server configuration will be documented together with
the Koyeb deployment setup once deployment is introduced.

``config/__init__.py``
~~~~~~~~~~~~~~~~~~~~~~

Marks ``config`` as a Python package.

It intentionally contains no project configuration.


Shared infrastructure
---------------------

``infrastructure/``
~~~~~~~~~~~~~~~~~~~

Contains reusable infrastructure utilities shared across Django applications
and project-level components.

It is a regular Python package and is not included in ``INSTALLED_APPS``.

``infrastructure/request_id.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides server-generated HTTP request correlation IDs. Hybrid middleware
supports sync and async requests, stores the active ID in a ``ContextVar``,
and returns it through the ``X-Request-ID`` response header. A logging filter
adds the request ID to console and file log records. The middleware also
records HTTP responses through ``aether.http`` before the request context is
cleared, using ``INFO`` for ordinary responses, ``WARNING`` for HTTP 429, and
``ERROR`` for HTTP 5xx. The application HTTP logger masks the entire suffix after
``/email/verify/``, ``/password/reset/confirm/`` and
``/email/change/confirm/`` without relying on
URL resolution, including for security redirects and unresolved paths.

``infrastructure/log_redaction.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines plain and colour-preserving logging formatters that redact
verification, password-reset and email-change URL paths after formatting, including
interpolated arguments and Django exception tracebacks. The configured
application/Django handlers use these formatters; external access logs are
not covered.

``infrastructure/request.py``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Provides shared HTTP request utilities for resolving and normalising client
IP addresses.

``_normalise_ip()`` validates and canonicalises IPv4 and IPv6 addresses,
including IPv4-mapped IPv6 addresses. Invalid addresses return ``None``.

``get_client_ip()`` resolves addresses according to the runtime environment.

Development and test environments use ``django-ipware`` with
``REMOTE_ADDR`` as the only permitted address source. Production explicitly
selects the last ``X-Forwarded-For`` address added by Koyeb and returns
``None`` when that header is missing or invalid; it does not fall back to
``REMOTE_ADDR``.

The production selection does not use the django-ipware
``CLIENT_IP_PROXY_ORDER`` setting. See :doc:`../security/django`
for the proxy trust policy and deployment requirements.

The shared resolver is used by django-axes for authentication lockout
protection and by the authentication audit handlers for client IP logging.


Project entry point
-------------------

``manage.py``
~~~~~~~~~~~~~

The command-line entry point for Django administrative tasks.

Common commands include:

.. code-block:: console

   uv run python manage.py check
   uv run python manage.py makemigrations
   uv run python manage.py migrate
   uv run python manage.py createsuperuser
   uv run python manage.py runserver

The full command reference is available in
:doc:`../reference/commands`.


Dependency and Python configuration
-----------------------------------

``pyproject.toml``
~~~~~~~~~~~~~~~~~~

Defines the Python project metadata and dependency configuration used by
``uv``.

It contains:

* project metadata;
* supported Python versions;
* runtime dependencies;
* development dependencies;
* ``uv`` configuration;
* pytest and coverage configuration;
* Pylint configuration.

Runtime dependencies are packages required by the application itself.
Development-only tools such as pytest, pytest-django, pytest-cov, Pylint, and
Sphinx belong to the development dependency group.

``colorlog`` is a runtime dependency because the logging configuration provides
colour-aware development console formatting.

``uv.lock``
~~~~~~~~~~~

The lock file generated and maintained by ``uv``.

It records the exact resolved dependency graph so that local development and
continuous integration use reproducible package versions.

The file is committed to the repository and should normally be updated through
``uv`` rather than edited manually.

``.python-version``
~~~~~~~~~~~~~~~~~~~

Defines the preferred Python version for local development.

The project may support more than one Python version, while this file provides
a consistent default for developers and tooling that understand
``.python-version`` files.

The primary CI quality job also uses this preferred version. Other supported
Python versions are verified separately by the compatibility matrix rather
than changing the project's local version pin.


Environment configuration
-------------------------

``.env.example``
~~~~~~~~~~~~~~~~

Provides the version-controlled template for the local development
environment.

It contains safe local defaults and placeholders for secrets that must be
configured after the file is copied to ``.env``. It must never contain real
development or production credentials.

The file is intentionally scoped to local development and is not an exhaustive
catalogue of every environment variable supported by Aether. Production-only
and deployment-specific configuration is documented separately.

The current template includes configuration for:

* runtime environment classification;
* local Django and security settings;
* a default-off staged registration setting;
* the local default email sender;
* the local PostgreSQL instance;
* ``DATABASE_URL`` and database connection behaviour;
* application language and time zone;
* logging levels.

The complete application environment-variable reference is maintained in
:doc:`../reference/environment-variables`.

``.env``
~~~~~~~~

The local environment file.

It is created from ``.env.example`` during local setup and is intentionally
excluded from version control because it may contain credentials and other
machine-specific values.

Production environments do not rely on the repository's local ``.env`` file.
Deployment configuration and secrets are supplied through the hosting
environment instead.


Local PostgreSQL infrastructure
-------------------------------

``compose.yaml``
~~~~~~~~~~~~~~~~

Defines the Docker Compose service used for the local PostgreSQL database.

The configuration currently provides:

* PostgreSQL 18;
* environment-based database name, user, and password;
* a host-only PostgreSQL port binding;
* persistent storage through a named Docker volume;
* a PostgreSQL health check.

Docker Compose is part of the local development environment only. The planned
production environment uses managed PostgreSQL instead.

See :doc:`../development/database` for the local database workflow and
:doc:`../deployment/index` for the current production direction.

Testing
-------

``tests/``
~~~~~~~~~~

Contains project-level automated tests for configuration, infrastructure, and
Django project entry points.

The current package contains:

``tests/settings_helpers.py``
   Provides synthetic environment settings, isolated settings-module execution,
   an explicit disabled registration flag for ordinary settings tests, and
   shared helpers for PostgreSQL configuration tests.

``tests/test_settings.py``
   Tests environment-file loading, core settings validation, and logging
   overrides.

``tests/test_settings_database.py``
   Tests database URL expansion, PostgreSQL-only configuration, and connection
   options.

``tests/test_settings_security.py``
   Tests runtime environment validation, production security requirements,
   HTTPS-related settings, and client IP resolution.

``tests/test_settings_email.py``
   Tests development and production email backend configuration and SMTP
   settings validation.

``tests/test_settings_registration.py``
   Tests the real default without local ``.env`` interference, explicit
   registration-flag values, and rejection of production opt-in. Registration
   HTTP behaviour is tested separately in ``accounts/tests/``.

``tests/test_database.py``
   Contains integration tests that verify PostgreSQL as the configured database
   backend and execute queries through Django's database connection.

``tests/test_django_entrypoints.py``
   Contains smoke tests for the ASGI application, WSGI application, and root
   URL configuration.

``tests/test_logging.py``
   Tests logging-level validation, development and production handlers,
   colour formatting, local file rotation, logger levels, propagation,
   and request ID filter configuration.

``tests/test_frontend.py``
   Tests shared form-field markup and its help/error ARIA references, reusable
   CSS files, breakpoint declarations, and base-template stylesheet inclusion.

``tests/test_template_translations.py``
   Tests active-language HTML attributes, representative translated sign-in
   and verification-email HTML headings, and translation markers in shared
   interface templates.

``tests/test_request_id.py``
   Verifies request ID generation, uniqueness, context isolation and cleanup,
   synchronous and asynchronous middleware, HTTP response logging levels,
   verification-path masking before URL resolution (including redirects and
   malformed paths), and authentication audit correlation.

``tests/test_request.py``
   Tests shared IP address normalisation, client IP resolution in development
   and production, untrusted forwarded prefixes, missing and invalid headers,
   and proxy-policy integration.

``tests/__init__.py``
   Marks the root test directory as a Python package.

The root ``tests/`` package is intended for project-wide configuration and
infrastructure tests. Tests that belong to a specific Django application should
normally live inside that application's own ``tests/`` package.

Aether uses ``pytest`` and ``pytest-django`` for test execution and
``pytest-cov`` for statement and branch coverage.

See :doc:`../development/testing` for the testing strategy, PostgreSQL test
database behaviour, coverage policy, and supported test commands.

Continuous integration
----------------------

``.github/workflows/code-quality.yml``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Defines the GitHub Actions workflow used for automated project validation.

The workflow has four distinct responsibilities:

``quality``
   Runs the complete project checks using the preferred Python version from
   ``.python-version``. It validates the lock file and installed dependencies,
   starts PostgreSQL, runs Django checks, checks static file collection in
   dry-run mode, applies migrations, executes the automated tests with coverage,
   runs Pylint, and builds the Sphinx documentation.

``python-compatibility``
   Runs the dependency, Django, migration, and test checks on Python 3.12 and
   3.13. Python 3.14 is not duplicated in this matrix because it is already
   exercised by the primary ``quality`` job.

``deployment-checks``
   Runs Django's deployment checks using a synthetic production-shaped
   configuration. It exercises the ``AETHER_ENVIRONMENT=production`` settings
   path without using real production credentials or defining the final Koyeb
   deployment policy.

``security``
   Audits the locked dependency graph for Python 3.12, 3.13, and 3.14 on Linux
   using ``uv audit``.

The test-oriented jobs share the same disposable Django environment and
PostgreSQL 18 service configuration. YAML anchors are used inside the workflow
to keep these shared definitions in one place.

The security job is independent of Django and PostgreSQL because dependency
auditing operates directly on the locked dependency graph.

See :doc:`../development/continuous-integration` for the detailed workflow and
:doc:`../security/dependencies` for dependency-security policy.


Documentation
-------------

``docs/``
~~~~~~~~~

Contains the Sphinx documentation project.

The documentation is intentionally separated from the root ``README.md``.
The README provides a concise project introduction and quick-start workflow,
while Sphinx contains the detailed development, architecture, deployment,
security, and reference documentation.

The directory contains:

.. code-block:: text

   docs/
   ├── source/
   │   ├── architecture/
   │   ├── deployment/
   │   ├── development/
   │   ├── getting-started/
   │   ├── integrations/
   │   ├── reference/
   │   ├── security/
   │   ├── conf.py
   │   └── index.rst
   ├── Makefile
   ├── make.bat
   └── README.md

``docs/source/``
~~~~~~~~~~~~~~~~

Contains the documentation source files.

The documentation is organised by purpose rather than by Python package:

``getting-started/``
   Initial setup and local development onboarding.

``development/``
   Development workflows such as PostgreSQL, automated testing, logging, code
   quality, continuous integration, frontend conventions, internationalisation,
   and documentation maintenance. The ``internationalisation.rst`` page records
   current translation rules and the scope of future language support.

``architecture/``
   Explanations of the project structure, configuration model, and architectural
   decisions.

``deployment/``
   Production deployment documentation. This section will expand when the
   Koyeb and Neon environments are implemented.

``integrations/``
   Documentation for provider-specific external-service integrations. The
   section currently documents Mailjet as the selected production email
   provider and will expand as additional integrations such as Google Calendar,
   external APIs, and cloud-backed file storage are introduced.

``security/``
   Security-related documentation covering Django security configuration,
   username-or-email authentication, email verification, profile access,
   brute-force protection, secret handling, dependency security, and future
   OAuth concerns.

``reference/``
   Precise technical reference material such as environment variables and
   commonly used commands.

``docs/source/conf.py``
~~~~~~~~~~~~~~~~~~~~~~~

Contains the Sphinx configuration.

It defines the documentation project metadata and build configuration. The
project version is read from ``pyproject.toml`` so that it does not need to be
duplicated manually in the documentation configuration.

The file is included in the project's Pylint checks.

``docs/source/index.rst``
~~~~~~~~~~~~~~~~~~~~~~~~~

The root page of the Sphinx documentation.

It defines the top-level documentation navigation and links the main
documentation sections together.

``docs/Makefile`` and ``docs/make.bat``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Convenience build helpers generated for the Sphinx documentation.

The documentation can also be built directly with ``sphinx-build``. See
:doc:`../development/documentation` for the supported build commands.

``docs/_build/``
~~~~~~~~~~~~~~~~

Contains generated Sphinx output.

This directory is generated locally or in CI and is excluded from version
control.


Repository documentation
------------------------

``README.md``
~~~~~~~~~~~~~

The main entry point for the repository.

It provides:

* a concise description of Aether;
* local requirements;
* the quick-start workflow;
* essential development and test commands;
* documentation build instructions;
* the current deployment direction.

Detailed technical explanations belong in the Sphinx documentation rather than
being duplicated in the README.

``LICENSE``
~~~~~~~~~~~

Contains the GNU Affero General Public License version 3 under which Aether is
distributed.


Version-control configuration
-----------------------------

``.gitignore``
~~~~~~~~~~~~~~

Defines files and directories that must not be committed.

This includes local environments, generated Python files, local credentials,
database artefacts, documentation build output, and development-tool caches.


Generated and local-only files
------------------------------

Several files and directories may exist in a local checkout without appearing
in the repository.

Important examples include:

``.env``
   Local environment configuration and credentials.

``.venv/``
   The local Python virtual environment managed by ``uv``.

``docs/_build/``
   Generated Sphinx documentation.

``locale/<language>/LC_MESSAGES/django.mo``
   Compiled GNU gettext catalogues generated locally and in CI from the
   tracked ``django.po`` sources for Ukrainian and Polish. These binaries
   and any generated ``.pot`` files are ignored by Git. See
   :doc:`../development/internationalisation` for the translation workflow.

``.pytest_cache/``
   Local pytest cache generated during test execution.

``__pycache__/``
   Generated Python bytecode cache directories.

``.coverage``
   Local coverage data generated while running the automated test suite.

``logs/``
   Local development logs generated by the rotating file handler. The directory
   contains ``aether.log`` and any rotated backups and is excluded from version
   control.

Docker volumes
   Persistent PostgreSQL data managed by Docker rather than stored inside the
   repository.

These artefacts are deliberately kept outside version control.


Future growth
-------------

The current structure should expand only when corresponding functionality is
introduced.

Expected areas include Django applications for the product domain, service
layers, external integrations, and provider-specific infrastructure.
Application-specific test packages should be introduced alongside the
components they verify.

The final package structure should be driven by implementation needs rather
than by creating placeholder modules in advance.

The architecture documentation should be updated whenever a structural change
introduces a new long-lived project component.
