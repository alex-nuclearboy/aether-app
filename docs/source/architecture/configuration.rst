Configuration model
===================

Aether uses environment-driven configuration so the same Django settings module
can serve local development and deployment environments.

Configuration sources
---------------------

Local development uses a repository-root ``.env`` file created from
``.env.example``. The local file is ignored by Git.

Deployment environments are expected to provide settings through process
environment variables. Existing process variables take precedence over values
loaded from ``.env``. This allows the same settings code to run locally and on
the deployment platform without a separate production settings module.

``.env.example`` is intentionally scoped to local development. It is not an
exhaustive manifest of every environment variable that may be used by a
deployment.

The complete application configuration contract is documented in
:doc:`../reference/environment-variables`. Deployment-platform mappings,
provider-specific values, and production secret storage belong in the
corresponding deployment or integration documentation.

Runtime environment classification
----------------------------------

Aether identifies the runtime environment explicitly through
``AETHER_ENVIRONMENT``.

The supported values are:

* ``development``;
* ``test``;
* ``production``.

Runtime environment classification is deliberately independent of
``DJANGO_DEBUG``. Disabling Django debug mode does not by itself mean that the
application is running in production; for example, CI may run with
``DJANGO_DEBUG=False`` while remaining a test environment.

The environment value is required and is normalised by trimming surrounding
whitespace and converting it to lowercase. Missing or unsupported values cause
configuration to fail during settings loading.

Validation
----------

Required and security-sensitive values fail early when configuration is missing
or invalid. The current settings validate:

* ``AETHER_ENVIRONMENT`` and its supported values;
* ``DJANGO_SECRET_KEY``;
* production debug mode;
* production allowed-host configuration;
* production session and CSRF cookie security;
* non-negative HSTS duration;
* ``DATABASE_URL``;
* the PostgreSQL URL scheme and required connection components;
* non-negative database connection lifetime;
* positive database connection timeout;
* configured logging levels;
* production email sender and SMTP configuration;
* positive SMTP port and timeout values;
* rejection of staged public registration in production.

When ``AETHER_ENVIRONMENT`` is ``production``, Aether additionally requires:

* ``DJANGO_DEBUG=False``;
* at least one configured allowed host;
* no wildcard ``*`` in ``DJANGO_ALLOWED_HOSTS``;
* secure session cookies;
* secure CSRF cookies;
* a non-empty default email sender;
* an SMTP host, username, and password;
* a positive SMTP port and connection timeout.

These checks express application-level production invariants without deriving
the runtime environment from ``DJANGO_DEBUG``.

Staged registration setting
---------------------------

``REGISTRATION_ENABLED`` is loaded from ``AETHER_REGISTRATION_ENABLED``
(default ``False``). When the setting is ``False``, ``/register/`` remains
available on GET, but its submit button is disabled and POST returns HTTP 405.

Development and test environments may explicitly set the flag to ``True``
to enable POST registration. A successful submission atomically creates an
unverified account and a PostgreSQL verification-email job, then redirects
to the token-free ``/register/check-email/`` page. No SMTP occurs during
registration and the new user is not signed in automatically. Invalid forms
and recognised identifier uniqueness conflicts display field errors. A job
creation failure rolls back account creation.

The setting cannot be enabled in production: settings loading raises
``ImproperlyConfigured`` until the remaining production
safeguards are implemented and reviewed. Public resend is available for
existing unverified public accounts; the worker handles delivery and retries.

Django security configuration
-----------------------------

HTTPS redirection, secure-cookie behaviour, trusted CSRF origins, and HSTS
settings are configurable through environment variables.

Some deployment-specific decisions are deliberately not enforced yet.
``SECURE_SSL_REDIRECT`` is configurable but is not currently a production
invariant, and ``SECURE_PROXY_SSL_HEADER`` is not configured until the
behaviour of the production reverse proxy has been verified.

HSTS can also be configured through the environment. The settings currently
reject a negative duration but do not require HSTS to be enabled in production.
The final HTTPS, proxy, and HSTS policy will be completed alongside the verified
deployment configuration.

See :doc:`../security/django` for the detailed Django security model.

Database URL references
-----------------------

For local development, ``DATABASE_URL`` can contain braced references such as
``${POSTGRES_USER}``. The project expands these references from environment
variables before the URL is parsed by ``django-environ``.

This lets Docker Compose and Django share the same local database values without
repeating the credentials in multiple settings.

Logging configuration
---------------------

Logging configuration is separated from the main Django settings module.

``config/settings.py`` reads the environment-specific logging levels and passes
them to ``config/logging.py``. The logging module validates those values and
builds the final Django ``LOGGING`` dictionary.

This separation keeps formatter, handler, rotation, and logger definitions out
of the main settings module while still allowing environment-specific defaults
and overrides.

Development uses coloured console output and a rotating local log file.
Production uses plain console logging only.

See :doc:`../development/logging` for the complete logging behaviour.

Internationalisation
--------------------

``DJANGO_LANGUAGE_CODE`` sets the default application language (``en-gb``),
while ``LANGUAGES`` explicitly enables ``en-gb``, ``uk`` and ``pl``. The
standard Django language-selection view persists the choice in a cookie.
``USE_I18N`` remains enabled. The shared header provides language selection
for the public and authenticated interfaces. Django Admin is not customised
beyond Django's standard localisation. Aether's Ukrainian and Polish
translations are maintained in the shared project ``locale/`` directory as
versioned ``django.po`` sources. Their ``django.mo`` counterparts are generated
locally and in CI before use and are ignored by Git. GNU gettext is a
system-level development prerequisite, not a Python dependency. The worker
outboxes do not yet persist a recipient's selected language.

See :doc:`../development/internationalisation` for coding conventions.

Email configuration
-------------------

Email delivery is environment-specific while the application-level SMTP
configuration remains provider-neutral.

Development and test environments configure Django's console email backend.
In ordinary local operation, the queue worker is the sending process, so a
verification message appears in the verification worker terminal and a
password-reset message appears in the password-reset worker terminal, not in
the ``runserver`` terminal. Automated Django tests can substitute their
in-memory email backend. No external SMTP connection is made in development.

Email verification, password recovery and account security use independent
PostgreSQL outboxes and commands: ``process_verification_email_queue``,
``process_password_reset_queue`` and ``process_security_email_queue``. Each
command requires ``--public-origin``; a production origin must use HTTPS.
All three workers must be deployed and supervised independently of the web
process when production deployment is implemented.

Production uses Django's SMTP email backend. The SMTP host, port, username,
password, and connection timeout are supplied through environment variables.
Explicit TLS is always enabled for the production SMTP connection and is not
exposed as an environment-controlled option.

``DJANGO_DEFAULT_FROM_EMAIL`` defines the default sender address. It is
available in all environments and must be non-empty in production.

The local ``.env.example`` contains only the development sender address.
Production-only SMTP variables are intentionally excluded from that template
and are documented in the environment-variable reference instead.

Aether uses Django's standard SMTP backend for production email delivery. The
application-level SMTP configuration is provider-neutral and does not
expose Mailjet-specific settings.

Mailjet is the currently selected production SMTP provider. Its SMTP endpoint,
credential mapping, sender verification requirements, and operational setup are
documented separately in :doc:`../integrations/mailjet`.

Production configuration
------------------------

Production is expected to supply a complete PostgreSQL connection URL and other
settings through the deployment environment. The exact Koyeb and Neon
configuration will be documented only after the production deployment is
implemented and verified.

See :doc:`../reference/environment-variables` for the current variable
reference.
