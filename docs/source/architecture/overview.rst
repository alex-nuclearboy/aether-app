Architecture overview
=====================

Aether is currently a Django web application with PostgreSQL as its required
database backend.

Current foundation
------------------

The implemented foundation consists of:

* Django 6.1;
* environment-driven settings through ``django-environ``;
* explicit ``development``, ``test``, and ``production`` runtime environment
  classification;
* production safety validation for debug mode, allowed hosts, and secure
  session and CSRF cookies;
* a default-off ``AETHER_REGISTRATION_ENABLED`` setting, with production
  activation rejected pending remaining operational and anti-abuse safeguards;
* shared client IP resolution with environment-specific proxy handling
  and IPv4/IPv6 normalisation;
* PostgreSQL access through Psycopg 3;
* PostgreSQL 18 for local development through Docker Compose;
* dependency and virtual-environment management through ``uv``;
* a project-specific Django user model provided by the ``accounts`` application,
  with explicit username syntax, mandatory validated email on managed account
  creation, and PostgreSQL constraints for non-blank email addresses and
  case-insensitive username and email uniqueness;
* a validated public-registration form and transactional account-creation
  service, with case-insensitive identifier checks, standard Django password
  rules, PostgreSQL uniqueness-race handling and atomic creation of the
  account and its verification job; registration POST is available only when
  the default-off development/test flag is enabled, not in production;
* PostgreSQL-backed request limits now enforced on staged registration POST,
  with HTTP 429 responses, a ``Retry-After`` header and fail-closed handling
  when the client IP address cannot be determined; public resend is also
  IP- and email-throttled, and never-verified registration email correction
  requires the registration password with independent IP/username limits;
* a manual Django management command for pruning expired public request
  counters in batches; scheduling it in production remains pending;
* a PostgreSQL verification email outbox and an independent worker with
  leases, bounded retries and explicit public origins; registration and
  authenticated profile views enqueue jobs without performing SMTP;
* a separate PostgreSQL password-reset outbox, independent worker and
  neutral public request flow, with email/IP limits, one-minute account
  cooldown, Django reset tokens and no automatic sign-in;
* shared email job leasing and retry helpers, with the queue-specific
  commands using ``EmailQueueMixin`` and separate polling processes;
* persistent per-account email verification state, initially unverified and
  matched against the current email independently from account activation;
* a per-account sign-in policy that requires current email verification only
  for accounts explicitly marked as requiring it, without changing Django's
  ``is_active`` semantics or existing Admin/CLI account access;
* synchronous and asynchronous authentication by username or email with
  case-insensitive lookups, using Django's standard password and permissions
  mechanisms;
* PostgreSQL-backed brute-force protection through django-axes, with a
  three-failure threshold, a 15-minute lockout, and shared username/email
  failure counters;
* application sign-in and sign-out using Django's session authentication,
  a neutral username-or-email form, CSRF protection, and safe redirects;
* server-generated request IDs for correlating HTTP and application logs;
* authentication auditing for successful logins, logouts, and lockouts,
  including client IP addresses and protected account identifiers;
* database-backed lockout deadline and remaining-time calculations,
  with UTC deadlines available for future authentication interfaces;
* an authenticated account profile with separate email and password change
  actions, CSRF-protected email verification requests, worker-rendered
  multipart messages, a PostgreSQL-backed request cooldown, and explicit
  POST confirmation;
* transactional verified email replacement with current-password validation,
  an expiring, account-bound link, cancellation and queued security notices
  for completed address and password changes;
* a ``core`` Django application providing a public home page with the
  full Aether logo;
* a shared base template with a fixed desktop header (sticky on mobile),
  a clickable brand link, anonymous ``Sign in``/``Sign up`` actions and
  authenticated profile/sign-out controls;
* a CSRF-protected three-language selector, translated project messages
  through shared Ukrainian and Polish gettext catalogues, and active-language
  HTML metadata; security email jobs persist the request language, while
  original verification and reset delivery jobs still lack that choice;
* shared Django form-field markup, reusable button and input styling,
  centralised light-only design tokens, and mobile-first responsive gutters;
* page-specific CSS, brand images, favicons, and Google Fonts typography;
* automated testing through ``pytest`` and ``pytest-django``;
* branch coverage reporting and enforcement through ``pytest-cov``;
* configurable application logging with coloured development output through
  ``colorlog`` and masking of verification, password-reset and email-change URL tokens;
* environment-specific email delivery through Django ``MAILERS``, using the
  console backend in development and test environments and authenticated SMTP
  in production;
* compatibility validation across Python 3.12, 3.13, and 3.14;
* installed-dependency consistency checking through ``uv pip check``;
* dependency vulnerability auditing through ``uv audit``;
* repository-level dependency vulnerability monitoring and security update
  pull requests through GitHub Dependabot;
* Pylint with Django-aware linting;
* Sphinx documentation;
* GitHub Actions for continuous quality, Python compatibility, Django
  deployment, and dependency-security checks.

The application layer is intentionally minimal at this stage. Product domains,
service boundaries, background work, and external-provider adapters should be
documented when they are introduced rather than being assumed in advance.

Confirmed platform direction
----------------------------

The planned production target is Koyeb for the Django application and Neon for
managed PostgreSQL. Production deployment has not yet been implemented.

Mailjet is the currently selected provider for production email delivery. Aether
is configured to use Mailjet through the provider-neutral SMTP configuration
documented in :doc:`../integrations/mailjet`.

Google Calendar, external APIs, and cloud-backed file storage remain confirmed
future integration areas. Their concrete architecture, permissions, synchronisation
behaviour, and provider-specific configuration will be documented alongside
the corresponding implementation.
