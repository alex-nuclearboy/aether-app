Logging
=======

Aether uses Python and Django logging with a project-specific configuration
defined in ``config/logging.py``.

The configuration is designed to provide detailed but controlled output during
local development while keeping production logging concise and suitable for a
container-based deployment environment.


Logging environments
--------------------

Development and production use different logging behaviour.

During local development:

* console output uses coloured log levels;
* application logging defaults to ``DEBUG``;
* Django logging defaults to ``INFO``;
* database query logging defaults to ``WARNING``;
* audit logging defaults to ``INFO``;
* logs are also written to a rotating local file.

In production:

* console output uses a plain formatter;
* application logging defaults to ``WARNING``;
* Django logging defaults to ``WARNING``;
* database query logging defaults to ``WARNING``;
* audit logging defaults to ``INFO``;
* no log files are written inside the application container.

Production logs are therefore emitted through the console handler, where they
can be collected by the hosting platform.


Logger groups
-------------

The current configuration defines the following logger groups.

``root``
   Fallback logger for libraries and code without a more specific logger.
   Its default level is ``WARNING``.

``aether``
   Main logger namespace for Aether application code. It defaults to
   ``DEBUG`` during development and ``WARNING`` in production.

``django``
   Django framework logging. It defaults to ``INFO`` during development and
   ``WARNING`` in production.

``django.db.backends``
   Django database query logging. It defaults to ``WARNING`` in all
   environments.

``aether.audit``
   Records security-relevant audit events independently of general application
   logging. It defaults to ``INFO`` in all environments.

``aether.http``
   Records HTTP responses independently at ``INFO`` level in all
   environments. See `Request correlation`_ for severity and request IDs.


Request correlation
-------------------

Aether assigns a new server-generated request ID to every HTTP request via
``infrastructure.request_id.request_id_middleware``. Each ID is a random UUID
represented as 32 hexadecimal characters. The ID is exposed through
``request.request_id`` and the ``X-Request-ID`` response header. Incoming
client-supplied request IDs are not trusted or reused.

The request middleware stores the ID in a ``ContextVar`` during request
processing and restores the previous context on completion, including when
processing raises an exception. Synchronous and asynchronous requests are
supported. Records outside request processing use ``request_id=-``.

``infrastructure.request_id.RequestIdFilter`` populates the ``request_id``
logging field for every configured console and file handler. This permits
messages from django-axes, Aether, and Django loggers produced during the
same request to be correlated without changing each log call.

The ``aether.http`` logger records HTTP responses while the request
context is active. Each record includes the request ID, HTTP method,
path, and response status code.

The logger is configured independently at ``INFO`` level in all
environments. Ordinary responses are logged at ``INFO``, HTTP 429
responses at ``WARNING``, and HTTP 5xx responses at ``ERROR``.

Verification, password-reset and email-change confirmation paths are masked before
they reach ``aether.http`` regardless of URL resolution. The middleware
replaces the entire suffix after ``/email/verify/``,
``/password/reset/confirm/`` or ``/email/change/confirm/`` with
``<redacted>/``, including identifiers and
tokens. This also covers early redirects and unresolved paths that return
HTTP 404. Other paths remain unchanged; these HTTP records do not include
query strings.

``infrastructure.log_redaction`` provides ``RedactingFormatter`` and
``RedactingColouredFormatter``. Configured Django and Aether handlers use
these formatters to mask the same paths **after message formatting**, including
interpolated arguments and exception tracebacks in ``django.request`` logs.
This covers the application's configured logging pipeline, not arbitrary
third-party, reverse-proxy, application-server or hosting-platform access
logs. Production ingress and platform logging require separate verification.

Routine ``django.server`` access messages are suppressed to avoid
duplicate HTTP records. Django may still emit diagnostic messages
through ``django.request`` after the middleware context has been
cleared; these records can contain ``request_id=-``.

A request ID is neither an account identity nor a session identifier. Each
HTTP request receives a different ID; distributed tracing, a persistent
audit-event ID and cross-request correlation are not implemented yet.


Authentication audit events
---------------------------

``accounts/audit.py`` registers receivers for Django's authentication signals
and the django-axes lockout signal through ``AccountsConfig.ready()``.
Authentication security events are written to ``aether.audit``:

``authentication.login_success``
   Emitted at ``INFO`` level on successful authentication. Includes the
   verified ``user_id``, ``identifier_hash``, and ``client_ip``.

``authentication.logout``
   Emitted at ``INFO`` level on authenticated logout. Includes the
   verified ``user_id``, ``identifier_hash``, and ``client_ip``.
   Anonymous logout signals do not produce audit messages.

``authentication.login_failed``
   Emitted at ``INFO`` level for a rejected login before lockout. Includes
   ``identifier_hash`` and ``client_ip``. The threshold-crossing attempt is
   represented by ``authentication.lockout`` instead.

``authentication.lockout``
   Emitted at ``WARNING`` level when the failure threshold first triggers a
   lockout. Includes ``identifier_hash``, ``client_ip``, ``failures``,
   ``duration_seconds``, ``retry_after_seconds``, and ``locked_until``.

``authentication.lockout_denied``
   Emitted at ``WARNING`` level for a subsequent blocked authentication POST.
   Includes ``identifier_hash``, ``client_ip`` and the current
   ``retry_after_seconds``. Ordinary login-page GET requests are not logged
   as failed or denied authentication attempts.


Audit identity policy
~~~~~~~~~~~~~~~~~~~~~

Authentication audit events use ``identifier_hash`` and ``client_ip`` as
common fields. The internal ``user_id`` is included only when a user's
identity has been confirmed through successful authentication.

Failed login and lockout events do not include ``user_id``. This does not
indicate whether the submitted account identifier exists; it means that
the identity of the requester has not been authenticated.

The ``identifier_hash`` is calculated from the canonical username using
a keyed SHA-256 HMAC. Known username and email login identifiers resolve
to the same canonical username, allowing successful and unsuccessful
authentication events to be correlated without exposing plaintext
account identifiers.

The fingerprint is not a permanent account identifier. Changing a username
or rotating the secret key used by the HMAC may prevent correlation with
older audit records.

Client IP addresses are resolved using
``infrastructure.request.get_client_ip``. Passwords, submitted credentials,
and session identifiers are not included in custom authentication audit
messages.

``duration_seconds`` represents the configured cool-off duration.
``retry_after_seconds`` is the remaining time at the moment of the audit
event; it is a snapshot, not a live countdown. ``locked_until`` is the
absolute deadline, written in UTC with second-level precision and an
explicit UTC offset.

Deadlines are derived from django-axes database records through
``accounts.lockouts.get_lockout_deadline``. Subsequent requests can calculate
the current remaining time using
``accounts.lockouts.get_lockout_remaining_seconds``; neither helper reads
log messages. Repeated requests during an existing lockout do not extend its
deadline or repeat ``authentication.lockout``; blocked POST requests produce
separate ``authentication.lockout_denied`` audit events. Failed-attempt tracking
and lockout enforcement remain the responsibility of django-axes; its own
sensitive-data masking is unchanged.

``accounts.lockout_responses.lockout_response`` supplies HTTP 429 responses
with a dynamic ``Retry-After`` header in seconds and ``Cache-Control:
no-store``. The remaining time is recalculated for each blocked request,
independently of the audit log. No dedicated lockout page or browser
countdown is implemented yet.

Python's standard logging formatters provide the server log timestamp in the
running process's local time. Aether does not convert that timestamp using
Django's ``TIME_ZONE`` setting. A consistent server time-zone policy,
preferably UTC in production, simplifies cross-system correlation. This is
separate from the UTC ``locked_until`` field and from future user-facing
local-time presentation.

Client IP addresses and security-event metadata can be personal or sensitive
data. Audit log access and retention must be controlled appropriately.

Existing handlers route audit events to the development console and rotating
local log file, or to the production console.


Application logger naming
-------------------------

Application code that should use ``APP_LOG_LEVEL`` must log under the
``aether`` namespace.

For example::

   import logging

   logger = logging.getLogger("aether.example")

Child loggers such as ``aether.accounts`` or ``aether.integrations.google``
inherit the ``aether`` logger configuration.

This namespace is intentional. Loggers outside ``aether.*`` do not inherit the
application logging level unless they are configured separately.


Log levels
----------

The following levels are supported:

* ``DEBUG``;
* ``INFO``;
* ``WARNING``;
* ``ERROR``;
* ``CRITICAL``.

Configured values are normalised to uppercase and validated during Django
settings loading. Unsupported values cause an ``ImproperlyConfigured`` error
rather than being silently accepted.


Environment overrides
---------------------

Logging levels can be overridden independently through environment variables:

* ``ROOT_LOG_LEVEL``;
* ``APP_LOG_LEVEL``;
* ``DJANGO_LOG_LEVEL``;
* ``DATABASE_LOG_LEVEL``;
* ``AUDIT_LOG_LEVEL``.

This allows temporary changes without modifying application code.

For example, SQL logging can be enabled locally by setting::

   DATABASE_LOG_LEVEL=DEBUG

Database ``DEBUG`` logging should be used only when investigating queries.
Leaving it enabled during normal development produces a large amount of output
and may expose query parameters in logs.


Coloured development output
----------------------------

Development console output uses ``colorlog``.

The current level colours are:

* ``DEBUG`` — cyan;
* ``INFO`` — green;
* ``WARNING`` — yellow;
* ``ERROR`` — red;
* ``CRITICAL`` — bold red.

Colour formatting is used only for the development console. File logging and
production console logging use a plain text formatter.


Local log files
---------------

When Django runs with ``DEBUG=True``, logging also writes to::

   logs/aether.log

The file uses ``RotatingFileHandler`` with:

* a maximum active file size of 5 MiB;
* three retained backup files;
* UTF-8 encoding.

The total maximum local storage is therefore approximately 20 MiB across the
active file and three backups.

The ``logs/`` directory is local-only and must remain excluded from version
control.


Production logging
------------------

When ``DEBUG=False``, the file handler is not configured.

Production logging is written only to the console using the plain formatter.
This avoids storing logs inside an ephemeral application container and allows
the deployment platform to collect them directly.


Sensitive data
--------------

Logs must never contain:

* passwords;
* Django secret keys;
* database passwords or complete credential-bearing database URLs;
* API keys;
* OAuth access or refresh tokens;
* session identifiers;
* CSRF tokens;
* submitted form contents containing sensitive data.

Debug logging does not remove this requirement. Sensitive values must not be
logged even during local development.

The ``process_verification_email_queue``, ``process_password_reset_queue``
and ``process_security_email_queue`` workers use the
``aether.email_worker`` logger. Unexpected template, token and mail-backend
errors record a job ID and exception type, not the exception message or
traceback, which might contain a sensitive URL. Unexpected polling or
database errors also log only the exception type. The workers do not intentionally log
recipient addresses, rendered email bodies or confirmation/reset tokens. In local development the console email backend deliberately prints
the complete message, including the link, to the **sending worker terminal**;
this is distinct from application logging and must not be enabled for
production delivery.

See :doc:`../security/secrets` for the general secret-handling policy.


Testing
-------

The logging configuration is covered by ``tests/test_logging.py``.
``tests/test_password_reset_logging.py`` verifies both URL masking layers,
plain and coloured formatters and configured handlers. HTTP middleware
coverage in ``tests/test_request_id.py`` includes pre-routing masking.

The tests verify:

* supported and invalid log levels;
* log-level normalisation;
* development and production formatters;
* local rotating file logging;
* production console-only logging;
* independently configured logger levels;
* propagation behaviour.

Authentication audit events are tested in ``accounts/tests/test_audit.py``.
The tests cover successful and failed Django Admin logins, authenticated
and anonymous logout, fingerprint consistency across email and username,
lockout events, UTC deadlines, remaining-time snapshots, and suppression of
duplicate lockout threshold events.

Lockout timing and expiry are tested in ``accounts/tests/test_lockouts.py``.

See :doc:`testing` for the general testing and coverage policy.
