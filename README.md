# Aether

[![Code Quality](https://github.com/alex-nuclearboy/aether-app/actions/workflows/code-quality.yml/badge.svg)](https://github.com/alex-nuclearboy/aether-app/actions/workflows/code-quality.yml)

Aether is an early-stage personal digital environment built with Django. It is intended to provide a common layer for organising information, tasks, knowledge, files, integrations, and automation without coupling the core application to a single external service.

The current foundation includes environment-driven Django configuration, PostgreSQL, a custom user model, protected username-or-email sign-in, staged registration and email verification, pre-verification email correction, and a public password-reset flow. Verification, password-reset and account-security messages use separate PostgreSQL outboxes, independently operated workers, and shared leasing and retry infrastructure. All use console delivery in development. Authenticated users can confirm a replacement email address and change their password; successful security changes enqueue notifications to verified addresses. The project also provides authentication auditing, request IDs and sensitive-URL redaction, responsive shared templates, Docker Compose, `uv`, automated tests with branch coverage, Pylint, Sphinx documentation, GitHub Actions and Dependabot security monitoring.

Aether supports three interface languages: **British English (`en-gb`)** (default), **Ukrainian (`uk`)**, and **Polish (`pl`)**.

The shared header provides automatic language switching without an additional confirmation button when JavaScript is enabled. Ukrainian and Polish translations are maintained in the project-level `locale/` directory using Django's standard gettext workflow (`makemessages` → editing `.po` → `compilemessages`). The `.po` sources are tracked in Git; the compiled `.mo` files are generated locally and in CI and are not tracked.

The catalogues cover messages currently marked for translation. Unmarked interface strings may still appear in English, and the original verification and password-reset delivery jobs do not yet preserve the language selected by the user. Account-security jobs persist and use the request language.

See [Internationalisation](docs/source/development/internationalisation.rst) for the translation workflow and maintenance instructions.

## Requirements

For local development, you need:

- Python 3.14 (recommended)
- `uv`
- Docker with Docker Compose support
- Git
- GNU gettext (a system-level tool, not a Python dependency; see [installation instructions](docs/source/development/internationalisation.rst#installing-gnu-gettext))

Aether currently supports Python 3.12–3.14.

Most development commands are platform-independent because Python tooling is run through `uv` and the local PostgreSQL database is provided through Docker Compose.

## Quick start

Clone the repository and install the project dependencies:

```console
git clone https://github.com/alex-nuclearboy/aether-app.git
cd aether-app
uv sync
```

### Create the local environment file

Copy `.env.example` to `.env`.

Windows Command Prompt:

```cmd
copy .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux and macOS:

```bash
cp .env.example .env
```

The `.env` file contains local configuration and credentials. It is ignored by Git and must not be committed to the repository.

The template sets `AETHER_ENVIRONMENT=development` for local use. Runtime environment classification is explicit and is independent of `DJANGO_DEBUG`. Keep the development value for the normal local workflow.

### Configure the Django secret key

Generate a local Django secret key:

```console
uv run python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the generated value into `DJANGO_SECRET_KEY` in `.env`:

```dotenv
DJANGO_SECRET_KEY=
```

### Configure the PostgreSQL password

Set a local PostgreSQL password in `POSTGRES_PASSWORD`:

```dotenv
POSTGRES_PASSWORD=
```

You can either choose a development-only password yourself or generate a random URL-safe value:

```console
uv run python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copy the generated value into `POSTGRES_PASSWORD` in `.env`.

If you choose the password manually, use only ASCII letters, digits, hyphens (`-`), and underscores (`_`). Avoid URL-reserved characters such as `@`, `:`, `/`, `?`, `#`, `%`, `&`, `+`, and `=`, because the same value is inserted directly into `DATABASE_URL`.

The remaining local PostgreSQL settings can normally keep the defaults provided by `.env.example`.

### Start PostgreSQL

Start the local PostgreSQL service:

```console
docker compose up -d
```

Check its status:

```console
docker compose ps
```

Once initialisation is complete, the database should report a `healthy` status.

### Initialise the database

Apply the Django migrations:

```console
uv run python manage.py migrate
```

Create a Django superuser for access to the administration site:

```console
uv run python manage.py createsuperuser
```

Django will prompt you for a username, email address, and password. Email is required and validated; creating a superuser does not send an email verification message. The superuser account is intended for local administration and development; do not reuse production credentials.

### Compile translations

From the repository root, compile the Ukrainian and Polish catalogues after configuring `.env` and before the first application or test run:

```console
uv run python manage.py compilemessages -l uk -l pl --ignore=.venv
```

Repeat this command after catalogue changes, including changes received through Git. Restart any running Django server or email worker to load the updated translations.

### Run the application

Start the Django development server:

```console
uv run python manage.py runserver
```

The public home page is available at [http://127.0.0.1:8000/](http://127.0.0.1:8000/). It displays the full Aether logo in the centre of the main content area, beneath a fixed desktop header (sticky on mobile) with a compact logo and navigation.

The interface does not yet include a sidebar or additional navigation menus.

The Django administration site remains available at [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/).

The public application sign-in page is available at
[http://127.0.0.1:8000/login/](http://127.0.0.1:8000/login/). Enter a username or email address and the account password. Anonymous users see **Sign in** and **Sign up** in the shared header; authenticated users see **My profile** and a POST-only **Sign out** control. The sign-in page also links to **Forgot your password?**. Registration remains disabled by default, independently of password recovery. Application login and Django Admin share brute-force protection and authentication auditing.

During local development, application logs are colourised in the console and are also written to the rotating `logs/aether.log` file. Logging levels can be controlled through the local environment configuration. See the [logging documentation](docs/source/development/logging.rst) for details.

### Correct a registration email before verification

The public `/register/correct-email/` page lets someone who entered the wrong
email during registration supply their username, registration password and
correct address. Only never-verified public registration accounts are eligible.
The request is rate-limited per client IP and username, returns a neutral result
and does not sign anyone in. If eligible, it cancels outstanding old-address
jobs and queues a replacement verification link atomically. The page is
available independently of the new-registration flag; production registration
is still disabled pending additional safeguards.

### Reset a forgotten password

The public [password-reset request page](http://127.0.0.1:8000/password/reset/)
accepts an email address independently of the registration gate. Valid requests
show a neutral result whether or not an eligible account exists. Eligible active
accounts must have a usable password and, when email verification is required,
a verified current address. PostgreSQL enforces independent per-IP and per-email
limits (10 and 3 POSTs per fixed UTC hour respectively), plus deduplication and
a one-minute account cooldown. The HTTP request creates an outbox job; it does
**not** send a message or sign the visitor in.

Run the separate password-reset worker in another terminal:

```console
uv run python manage.py process_password_reset_queue --public-origin=http://127.0.0.1:8000
```

Or process at most one job using `--once`. In development, this worker prints
the plain-text and HTML email to its own console, without external SMTP. Open
the link, follow Django's token-free intermediate URL, and set a new password.
A successful reset invalidates the old token but does **not** sign the user in.
The login page remains the entry point afterwards. An outstanding reset job is
removed when its user is deleted (by database cascade), or cancelled by the
worker if the account becomes ineligible or its password, email or login state
changes before delivery.

Password-reset jobs use their **own** PostgreSQL queue and worker. Starting
`process_verification_email_queue` does not process password resets.

### Change your password while signed in

Open [My profile](http://127.0.0.1:8000/profile/) and select **Change password**,
or open `/profile/change-password/` directly. This authenticated, CSRF-protected
form requires the existing password, a new password and its confirmation.
Django's password validators apply. A successful change returns to the
profile with a translated confirmation message, preserves the current session
and makes other sessions and previously issued password-reset tokens invalid.
The worker will cancel a queued password-reset email if the password has
changed before delivery. A successful password change or completed password
reset queues a security notification to the verified current email address and
invalidates outstanding email-change proposals.

### Change your email address while signed in

Open **My profile → Change email address** and enter the new address and
current password. The original email remains active until the replacement is
confirmed. A maximum of five submissions per account per fixed UTC hour is
allowed. The latest valid request replaces any previous proposal; the profile
also offers a CSRF-protected cancellation action.

Run the security email worker in a separate terminal:

```console
uv run python manage.py process_security_email_queue --public-origin=http://127.0.0.1:8000
```

In development, open the confirmation link printed in that terminal within
24 hours of the request. Sign in to the same account if necessary and reopen
the original link; the confirmation page does not place the token in a login
redirect. Confirm explicitly using the POST form. Only then does the verified
address change. Earlier reset links remain invalid even if the former address
is later restored. The existing session is preserved; notifications to the
previously verified email address are queued rather than sent inside the HTTP
request. The same worker sends password-change/reset notifications. These
notices never include passwords, tokens or the replacement address.

Use `--once` for a single queued security email. Run the other two workers
separately for the original email-verification and password-reset flows.

### Process queued verification emails

Registration, profile verification, public resend and pre-verification email
correction requests queue email jobs in PostgreSQL;
they do not contact SMTP from HTTP requests. To process those jobs locally,
run the independent worker in a second terminal:

```console
uv run python manage.py process_verification_email_queue --public-origin=http://127.0.0.1:8000
```

The development mailer writes messages to this worker console. Stop the worker
with `Ctrl+C`, or pass `--once` to process at most one job. Failed delivery
uses bounded retries, including unexpected rendering and mail-backend errors.
The continuous worker also resumes polling after unexpected infrastructure
errors. Production requires an independently deployed and monitored worker,
with a trusted HTTPS public origin and SMTP configuration. See the
[deployment guide](docs/source/deployment/index.rst) for prerequisites.

To stop the development server, press `Ctrl+C` in the terminal where `runserver` is running. Then stop PostgreSQL with:

```console
docker compose down
```

The named database volume is preserved.

## Development checks

With GNU gettext available on `PATH` and the local PostgreSQL service running, check both translation catalogues for active untranslated and fuzzy entries as described in the [code quality guide](docs/source/development/code-quality.rst#translation-catalogue-checks). Resolve any reported entries before compilation.

Run the current project checks before committing changes:

```console
uv lock --check
uv pip check
uv audit --preview-features audit-command --locked
uv run python manage.py check
uv run python manage.py makemigrations --check --dry-run
uv run python manage.py collectstatic --noinput --dry-run
uv run python manage.py compilemessages -l uk -l pl --ignore=.venv
uv run pytest
uv run pylint config accounts core infrastructure tests manage.py docs/source/conf.py
uv run sphinx-build -E -a -W -n -T -b html docs/source docs/_build/html
```

GitHub Actions runs the full project checks against the preferred Python version defined in `.python-version`, verifies compatibility with Python 3.12 and 3.13, runs Django deployment checks against a synthetic production-shaped configuration, and audits the locked dependency graph for Python 3.12–3.14 on Linux.

The canonical quality job installs GNU gettext, checks both translation catalogues for active untranslated and fuzzy entries, and compiles them before testing. The compatibility jobs also install GNU gettext and compile the catalogues, use a temporary PostgreSQL 18 instance, and run the Django checks, committed migrations, and automated test suite against the additional supported Python versions.

GitHub Dependabot provides an additional dependency-security layer. Dependabot alerts monitor supported dependencies for known vulnerabilities, and Dependabot security updates can open remediation pull requests when a compatible security fix is available.

Routine Dependabot version updates are intentionally disabled. Dependency upgrades that are unrelated to a known security issue remain a manual maintenance decision.

## Documentation

Detailed project documentation lives in [`docs/`](docs/README.md) and is built with Sphinx. It covers development workflows, PostgreSQL, automated testing and coverage, logging, architecture, configuration, CI, security, environment variables, commands, deployment status, and current and planned integrations.

Build the documentation from the repository root with:

```console
uv run sphinx-build -E -a -W -n -T -b html docs/source docs/_build/html
```

The generated HTML is written to `docs/_build/html/` and is not committed to the repository.

## Deployment direction

The planned production environment uses Koyeb for application hosting and Neon for managed PostgreSQL. Mailjet is the currently selected provider for production email delivery. Aether is configured to use Mailjet through Django's standard SMTP backend.

Google Calendar, external APIs, and cloud-backed file storage remain planned integration areas. Detailed provider-specific configuration is maintained in the Sphinx documentation as integrations are implemented and verified.

## License

Aether is licensed under the GNU Affero General Public License v3.0 only. See [`LICENSE`](LICENSE) for details.
